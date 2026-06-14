"""
Views for the cipher system web interface.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
import json
import re
from datetime import datetime, timedelta

from .models import UserProfile, EncryptionRecord, NotificationSubscription
from .cipher_utils import AtbashCipher, CaesarCipher, VigenereCipher, generate_random_key, generate_random_shift
from .notification_services import QRCodeService
from .forms import UserRegistrationForm, LoginForm, EncryptionForm, NotificationForm
from .tasks import send_daily_notifications
from .notification_services import DailyContentService, EmailNotificationService


def home(request):
    """Home page view."""
    return render(request, 'home.html')


def register(request):
    """User registration view."""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    # Create user
                    user = User.objects.create_user(
                        username=form.cleaned_data['username'],
                        email=form.cleaned_data['email'],
                        password=form.cleaned_data['password']
                    )
                    
                    # Create user profile
                    UserProfile.objects.create(
                        user=user,
                        phone_number=form.cleaned_data.get('phone_number', '')
                    )
                    
                    messages.success(request, 'Registration successful! Please log in.')
                    return redirect('login')
            except Exception as e:
                messages.error(request, f'Registration failed: {str(e)}')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'register.html', {'form': form})


def user_login(request):
    """User login view with attempt tracking."""
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            
            try:
                user = User.objects.get(username=username)
                profile = UserProfile.objects.get(user=user)
                
                # Check if user is blocked
                if profile.is_blocked:
                    if profile.blocked_until and profile.blocked_until > timezone.now():
                        messages.error(request, 'Your account is temporarily blocked. Please try again later.')
                        return render(request, 'login.html', {'form': form})
                    else:
                        # Unblock user if block period has expired
                        profile.is_blocked = False
                        profile.failed_login_attempts = 0
                        profile.blocked_until = None
                        profile.save()
                
                # Authenticate user
                user = authenticate(request, username=username, password=password)
                if user is not None:
                    # Reset failed attempts on successful login
                    profile.failed_login_attempts = 0
                    profile.is_blocked = False
                    profile.blocked_until = None
                    profile.save()
                    
                    login(request, user)
                    messages.success(request, 'Login successful!')
                    return redirect('dashboard')
                else:
                    # Increment failed attempts
                    profile.failed_login_attempts += 1
                    
                    if profile.failed_login_attempts >= 3:
                        # Block user for 1 hour
                        profile.is_blocked = True
                        profile.blocked_until = timezone.now() + timedelta(hours=1)
                        messages.error(request, 'Account blocked due to multiple failed login attempts. Try again in 1 hour.')
                    else:
                        remaining_attempts = 3 - profile.failed_login_attempts
                        messages.error(request, f'Invalid credentials. {remaining_attempts} attempts remaining.')
                    
                    profile.save()
            except User.DoesNotExist:
                messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    
    return render(request, 'login.html', {'form': form})


@login_required
def user_logout(request):
    """User logout view."""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')


@login_required
def dashboard(request):
    """User dashboard view."""
    user = request.user
    profile = UserProfile.objects.get(user=user)
    
    # Get recent encryption records
    recent_records = EncryptionRecord.objects.filter(user=user).order_by('-created_at')[:10]
    
    # Get notification subscription
    try:
        subscription = NotificationSubscription.objects.get(user=user)
    except NotificationSubscription.DoesNotExist:
        subscription = None
    
    context = {
        'user': user,
        'profile': profile,
        'recent_records': recent_records,
        'subscription': subscription,
    }
    
    return render(request, 'dashboard.html', context)


@login_required
def encrypt_text(request):
    """Encrypt text using selected cipher."""
    if request.method == 'POST':
        form = EncryptionForm(request.POST)
        if form.is_valid():
            try:
                user = request.user
                text = form.cleaned_data['text']
                cipher_type = form.cleaned_data['cipher_type']
                key = form.cleaned_data.get('key', '')
                
                # Encrypt text based on cipher type
                if cipher_type == 'atbash':
                    encrypted_text = AtbashCipher.encrypt(text)
                    key_used = None
                elif cipher_type == 'caesar':
                    shift = int(key) if key.isdigit() else generate_random_shift()
                    encrypted_text = CaesarCipher.encrypt(text, shift)
                    key_used = str(shift)
                elif cipher_type == 'vigenere':
                    key_used = key if key else generate_random_key()
                    encrypted_text = VigenereCipher.encrypt(text, key_used)
                
                # Generate QR code
                qr_service = QRCodeService()
                qr_path, qr_url = qr_service.generate_qr_code(
                    encrypted_text,
                    f"{cipher_type}_{user.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                )
                
                # Save encryption record
                record = EncryptionRecord.objects.create(
                    user=user,
                    cipher_type=cipher_type,
                    original_text=text,
                    encrypted_text=encrypted_text,
                    key=key_used,
                    qr_code_path=qr_path
                )
                
                context = {
                    'original_text': text,
                    'encrypted_text': encrypted_text,
                    'cipher_type': cipher_type,
                    'key': key_used,
                    'qr_code_url': qr_url,
                    'record_id': record.id,
                }
                
                return render(request, 'encryption_result.html', context)
                
            except Exception as e:
                messages.error(request, f'Encryption failed: {str(e)}')
    else:
        form = EncryptionForm()
    
    return render(request, 'encrypt.html', {'form': form})


@login_required
def decrypt_text(request):
    """Decrypt text using selected cipher."""
    if request.method == 'POST':
        form = EncryptionForm(request.POST)
        if form.is_valid():
            try:
                text = form.cleaned_data['text']
                cipher_type = form.cleaned_data['cipher_type']
                key = form.cleaned_data.get('key', '')
                
                # Decrypt text based on cipher type
                if cipher_type == 'atbash':
                    decrypted_text = AtbashCipher.decrypt(text)
                elif cipher_type == 'caesar':
                    shift = int(key) if key.isdigit() else 0
                    decrypted_text = CaesarCipher.decrypt(text, shift)
                elif cipher_type == 'vigenere':
                    decrypted_text = VigenereCipher.decrypt(text, key)
                
                context = {
                    'encrypted_text': text,
                    'decrypted_text': decrypted_text,
                    'cipher_type': cipher_type,
                    'key': key,
                }
                
                return render(request, 'decryption_result.html', context)
                
            except Exception as e:
                messages.error(request, f'Decryption failed: {str(e)}')
    else:
        form = EncryptionForm()
    
    return render(request, 'decrypt.html', {'form': form})


@login_required
def manage_notifications(request):
    """Manage notification subscriptions."""
    if request.method == 'POST':
        form = NotificationForm(request.POST)
        if form.is_valid():
            try:
                subscription, created = NotificationSubscription.objects.get_or_create(
                    user=request.user,
                    defaults={
                        'email': form.cleaned_data['email'],
                        'phone_number': form.cleaned_data.get('phone_number', ''),
                        'is_active': form.cleaned_data['is_active']
                    }
                )
                
                if not created:
                    subscription.email = form.cleaned_data['email']
                    subscription.phone_number = form.cleaned_data.get('phone_number', '')
                    subscription.is_active = form.cleaned_data['is_active']
                    subscription.save()
                
                messages.success(request, 'Notification settings updated successfully!')
                return redirect('dashboard')
                
            except Exception as e:
                messages.error(request, f'Failed to update notification settings: {str(e)}')
    else:
        try:
            subscription = NotificationSubscription.objects.get(user=request.user)
            form = NotificationForm(initial={
                'email': subscription.email,
                'phone_number': subscription.phone_number,
                'is_active': subscription.is_active
            })
        except NotificationSubscription.DoesNotExist:
            form = NotificationForm()
    
    return render(request, 'notifications.html', {'form': form})


@login_required
def encryption_history(request):
    """View encryption history with JSON-safe data for frontend."""
    records = EncryptionRecord.objects.filter(user=request.user).order_by('-created_at')

    history_data = [
        {
            "id": record.id,
            "cipher_type": record.cipher_type,
            "original_text": record.original_text[:100],  # safe truncation
            "encrypted_text": record.encrypted_text[:100],
            "key": record.key if record.key else "N/A",
            "created_at": record.created_at.strftime("%b %d, %Y %H:%M"),
            "has_qr": bool(record.qr_code_path),
        }
        for record in records
    ]

    return render(request, "encryption_history.html", {
        "history_data": history_data
    })



@login_required
def api_demo(request):
    """Demo page showing API integration with encryption and QR code generation."""
    if request.method == 'POST':
        try:
            from .api_services import JokeAPIService
            from .notification_services import QRCodeService
            
            # Get a joke
            joke_service = JokeAPIService()
            joke = joke_service.get_joke()
            
            if joke:
                # Encrypt the joke with all three ciphers
                atbash_encrypted = AtbashCipher.encrypt(joke)
                caesar_encrypted = CaesarCipher.encrypt(joke, 13)  # ROT13
                vigenere_encrypted = VigenereCipher.encrypt(joke, 'SECRET')
                
                # Store joke data in session for email sending
                request.session['api_demo_joke'] = {
                    'original': joke,
                    'atbash_encrypted': atbash_encrypted,
                    'caesar_encrypted': caesar_encrypted,
                    'vigenere_encrypted': vigenere_encrypted,
                    'timestamp': timezone.now().isoformat()
                }
                
                # Generate QR codes for original joke and each encrypted version
                qr_service = QRCodeService()
                qr_codes = {}
                
                # QR code for original joke
                original_qr_path, original_qr_url = qr_service.generate_qr_code(
                    joke,
                    f"demo_original_{request.user.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                )
                qr_codes['original'] = original_qr_url
                
                # QR codes for encrypted versions
                for cipher_type, encrypted_text in [
                    ('atbash', atbash_encrypted),
                    ('caesar', caesar_encrypted),
                    ('vigenere', vigenere_encrypted)
                ]:
                    qr_path, qr_url = qr_service.generate_qr_code(
                        encrypted_text,
                        f"demo_{cipher_type}_{request.user.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                    )
                    qr_codes[cipher_type] = qr_url
                
                context = {
                    'original_joke': joke,
                    'atbash_encrypted': atbash_encrypted,
                    'caesar_encrypted': caesar_encrypted,
                    'vigenere_encrypted': vigenere_encrypted,
                    'qr_codes': qr_codes,
                    'api_source': 'Random Joke API',
                    'fetch_time': timezone.now().strftime('%Y-%m-%d %H:%M:%S')
                }
                
                return render(request, 'api_demo_result.html', context)
            else:
                messages.error(request, 'Failed to fetch joke from API.')
        except Exception as e:
            messages.error(request, f'Demo failed: {str(e)}')
    
    return render(request, 'api_demo.html')


@login_required
def trigger_daily_notifications(request):
    """Manually trigger the daily notifications task."""
    if not request.user.is_staff:
        return HttpResponse(status=403)
    send_daily_notifications.delay()
    messages.success(request, 'Daily notifications task triggered.')
    return redirect('dashboard')


@login_required
def send_api_demo_email(request):
    """Send the API demo joke and its encrypted variants to a specified email."""
    if request.method != 'POST':
        return HttpResponse(status=405)

    to_email = request.POST.get('to_email', '').strip()
    try:
        validate_email(to_email)
    except ValidationError:
        return JsonResponse({'ok': False, 'error': 'Invalid recipient email'}, status=400)

    try:
        # Get joke data from session (stored during API demo)
        joke_data = request.session.get('api_demo_joke')
        if not joke_data:
            return JsonResponse({'ok': False, 'error': 'No joke data found. Please run the API demo first.'}, status=400)

        # Use the same joke from the API demo
        joke = joke_data['original']
        atbash_encrypted = joke_data['atbash_encrypted']
        caesar_encrypted = joke_data['caesar_encrypted']
        vigenere_encrypted = joke_data['vigenere_encrypted']

        # Generate QR codes and capture URLs for email display
        qr_service = QRCodeService()
        _, original_qr_url = qr_service.generate_qr_code(
            joke,
            f"email_demo_original_{request.user.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        )
        original_qr_data_uri = qr_service.generate_qr_code_for_email(joke)
        qr_urls = {
            'original': original_qr_url,
            'original_data_uri': original_qr_data_uri
        }
        for cipher_type, encrypted_text in [
            ('atbash', atbash_encrypted),
            ('caesar', caesar_encrypted),
            ('vigenere', vigenere_encrypted)
        ]:
            _, qr_url = qr_service.generate_qr_code(
                encrypted_text,
                f"email_demo_{cipher_type}_{request.user.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            )
            qr_data_uri = qr_service.generate_qr_code_for_email(encrypted_text)
            qr_urls[cipher_type] = {
                'url': qr_url,
                'data_uri': qr_data_uri
            }

        # Render email HTML
        from django.template.loader import render_to_string
        html = render_to_string('emails/api_demo_joke.html', {
            'user': request.user,
            'original_joke': joke,
            'atbash_encrypted': atbash_encrypted,
            'caesar_encrypted': caesar_encrypted,
            'vigenere_encrypted': vigenere_encrypted,
            'qr_urls': qr_urls,
        })

        email_service = EmailNotificationService()
        subject = 'API Demo: Joke + Encrypted Versions'
        
        # Try sending with QR attachments for better compatibility
        qr_codes_data = {
            'original': joke,
            'atbash': atbash_encrypted,
            'caesar': caesar_encrypted,
            'vigenere': vigenere_encrypted
        }
        
        # Send with attachments (more reliable for QR codes)
        success = email_service.send_html_with_qr_attachments(to_email, subject, html, qr_codes_data)
        
        if not success:
            # Fallback to regular HTML email
            success = email_service.send_html(to_email, subject, html)
        
        return JsonResponse({'ok': success})
    except Exception as e:
        return JsonResponse({'ok': False, 'error': str(e)}, status=500)


@login_required
def api_daily_content(request):
    """Return current daily content (joke, word, quote) as JSON."""
    service = DailyContentService()
    content = service.generate_daily_content()
    return JsonResponse({'content': content})


@login_required
def send_joke_email(request):
    """Send a fresh joke to the logged-in user's email (Gmail if configured)."""
    from .api_services import JokeAPIService
    joke_service = JokeAPIService()
    joke = joke_service.get_joke()
    if not joke:
        return JsonResponse({'ok': False, 'error': 'Failed to fetch a joke'}, status=500)
    email_service = EmailNotificationService()
    subject = "Your Daily Joke"
    html = f"""
        <h2>Here is your joke 😄</h2>
        <p style='font-size:16px'>{joke}</p>
        <hr/>
        <p>Sent by Cipher System</p>
    """
    try:
        email_service.send_html(request.user.email, subject, html)
        return JsonResponse({'ok': True})
    except Exception as e:
        return JsonResponse({'ok': False, 'error': str(e)}, status=500)
