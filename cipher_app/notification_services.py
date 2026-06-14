"""
Notification services for sending emails and SMS.
"""

import qrcode
import io
import base64
from django.core.mail import send_mail, EmailMultiAlternatives
from django.conf import settings
from django.template.loader import render_to_string

# Optional imports - will work without these packages
try:
    from twilio.rest import Client
    TWILIO_AVAILABLE = True
except ImportError:
    TWILIO_AVAILABLE = False

try:
    import sendgrid
    from sendgrid.helpers.mail import Mail
    SENDGRID_AVAILABLE = True
except ImportError:
    SENDGRID_AVAILABLE = False
from .models import NotificationSubscription, EncryptionRecord
from .cipher_utils import AtbashCipher, CaesarCipher, VigenereCipher
from .api_services import JokeAPIService, WordOfTheDayService, QuoteAPIService
import os


class QRCodeService:
    """Service for generating QR codes."""
    
    @staticmethod
    def generate_qr_code(text, filename=None):
        """Generate QR code for given text."""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(text)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        if not filename:
            filename = f"qr_{hash(text)}.png"
        
        # Ensure media directory exists
        media_path = os.path.join(settings.MEDIA_ROOT, 'qr_codes')
        os.makedirs(media_path, exist_ok=True)
        
        file_path = os.path.join(media_path, filename)
        img.save(file_path)
        
        return file_path, f"{settings.MEDIA_URL}qr_codes/{filename}"
    
    @staticmethod
    def generate_qr_code_for_email(text):
        """Generate QR code as base64 data URI for email embedding."""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(text)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convert to base64 data URI
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        image_data = buffer.getvalue()
        base64_data = base64.b64encode(image_data).decode('utf-8')
        data_uri = f"data:image/png;base64,{base64_data}"
        
        return data_uri
    
    @staticmethod
    def generate_qr_code_bytes(text):
        """Generate QR code as bytes for email attachment."""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(text)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convert to bytes
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        return buffer.getvalue()


class EmailNotificationService:
    """Service for sending email notifications."""
    
    def __init__(self):
        self.sendgrid_api_key = getattr(settings, 'SENDGRID_API_KEY', '')
    
    def send_html(self, email, subject, html_content):
        """Send a simple HTML email using SendGrid if configured, otherwise Django email backend."""
        try:
            if self.sendgrid_api_key and SENDGRID_AVAILABLE:
                return self._send_with_sendgrid(email, subject, html_content)
            else:
                return self._send_with_django(email, subject, html_content)
        except Exception as e:
            print(f"Error sending email: {e}")
            return False
    
    def send_html_with_qr_attachments(self, email, subject, html_content, qr_codes_data):
        """Send HTML email with QR codes as attachments for better compatibility."""
        try:
            # Create email with attachments
            msg = EmailMultiAlternatives(
                subject=subject,
                body='Please view this email in HTML format to see the QR codes.',
                from_email=settings.EMAIL_HOST_USER,
                to=[email]
            )
            
            # Attach HTML content
            msg.attach_alternative(html_content, "text/html")
            
            # Attach QR codes as files
            qr_service = QRCodeService()
            for i, (name, text) in enumerate(qr_codes_data.items()):
                qr_bytes = qr_service.generate_qr_code_bytes(text)
                msg.attach(
                    f'qr_code_{name}.png',
                    qr_bytes,
                    'image/png'
                )
            
            # Send email
            msg.send()
            print(f"Email sent with QR attachments to {email}")
            return True
            
        except Exception as e:
            print(f"Error sending email with attachments: {e}")
            return False
    
    def send_encrypted_content_email(self, user, encrypted_content, cipher_type, qr_code_path=None):
        """Send email with encrypted content and QR code."""
        subject = f"Your {cipher_type.upper()} Encrypted Content"
        
        # Generate embedded QR code for email
        qr_service = QRCodeService()
        qr_data_uri = qr_service.generate_qr_code_for_email(encrypted_content)
        
        # Create HTML email content
        html_content = render_to_string('emails/encrypted_content.html', {
            'user': user,
            'cipher_type': cipher_type,
            'encrypted_content': encrypted_content,
            'qr_code_path': qr_code_path,  # Keep for backward compatibility
            'qr_code_data_uri': qr_data_uri,  # New embedded QR code
        })
        
        try:
            if self.sendgrid_api_key and SENDGRID_AVAILABLE:
                self._send_with_sendgrid(user.email, subject, html_content)
            else:
                self._send_with_django(user.email, subject, html_content)
            return True
        except Exception as e:
            print(f"Error sending email: {e}")
            return False
    
    def _send_with_sendgrid(self, email, subject, html_content):
        """Send email using SendGrid."""
        sg = sendgrid.SendGridAPIClient(api_key=self.sendgrid_api_key)
        message = Mail(
            from_email='noreply@cipher-system.com',
            to_emails=email,
            subject=subject,
            html_content=html_content
        )
        response = sg.send(message)
        return response.status_code == 202
    
    def _send_with_django(self, email, subject, html_content):
        """Send email using Django's email backend."""
        try:
            send_mail(
                subject=subject,
                message='',  # Plain text version
                html_message=html_content,
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[email],
                fail_silently=False,
            )
            return True
        except Exception as e:
            print(f"Error sending email with Django: {e}")
            return False


class SMSNotificationService:
    """Service for sending SMS notifications."""
    
    def __init__(self):
        if TWILIO_AVAILABLE:
            self.client = Client(
                getattr(settings, 'TWILIO_ACCOUNT_SID', ''),
                getattr(settings, 'TWILIO_AUTH_TOKEN', '')
            )
            self.from_number = getattr(settings, 'TWILIO_PHONE_NUMBER', '')
        else:
            self.client = None
            self.from_number = None
    
    def send_encrypted_content_sms(self, phone_number, encrypted_content, cipher_type):
        """Send SMS with encrypted content."""
        message = f"Your {cipher_type.upper()} encrypted content:\n{encrypted_content[:100]}{'...' if len(encrypted_content) > 100 else ''}"
        
        try:
            if not TWILIO_AVAILABLE or not self.client:
                print("Twilio not available - SMS not sent")
                return False
                
            message = self.client.messages.create(
                body=message,
                from_=self.from_number,
                to=phone_number
            )
            return message.sid is not None
        except Exception as e:
            print(f"Error sending SMS: {e}")
            return False


class DailyContentService:
    """Service for generating and sending daily content."""
    
    def __init__(self):
        self.joke_service = JokeAPIService()
        self.word_service = WordOfTheDayService()
        self.quote_service = QuoteAPIService()
        self.email_service = EmailNotificationService()
        self.sms_service = SMSNotificationService()
        self.qr_service = QRCodeService()
    
    def generate_daily_content(self):
        """Generate daily content (joke, word, quote) and encrypt them."""
        content = {}
        
        # Get joke and encrypt it
        joke = self.joke_service.get_joke()
        if joke:
            content['joke'] = {
                'original': joke,
                'atbash': AtbashCipher.encrypt(joke),
                'caesar': CaesarCipher.encrypt(joke, 13),  # ROT13
                'vigenere': VigenereCipher.encrypt(joke, 'SECRET')
            }
        
        # Get word of the day and encrypt it
        word_data = self.word_service.get_word_of_the_day()
        if word_data:
            word_text = f"{word_data['word']}: {word_data['definition']}"
            content['word'] = {
                'original': word_text,
                'atbash': AtbashCipher.encrypt(word_text),
                'caesar': CaesarCipher.encrypt(word_text, 13),
                'vigenere': VigenereCipher.encrypt(word_text, 'SECRET')
            }
        
        # Get quote and encrypt it
        quote_data = self.quote_service.get_quote()
        if quote_data:
            quote_text = f'"{quote_data["text"]}" - {quote_data["author"]}'
            content['quote'] = {
                'original': quote_text,
                'atbash': AtbashCipher.encrypt(quote_text),
                'caesar': CaesarCipher.encrypt(quote_text, 13),
                'vigenere': VigenereCipher.encrypt(quote_text, 'SECRET')
            }
        
        return content
    
    def send_daily_notifications(self):
        """Send daily notifications to all subscribed users."""
        subscriptions = NotificationSubscription.objects.filter(is_active=True)
        content = self.generate_daily_content()
        
        for subscription in subscriptions:
            try:
                # Generate embedded QR codes for each encrypted content
                qr_codes = {}
                for content_type, encryptions in content.items():
                    qr_codes[content_type] = {}
                    for cipher_type, encrypted_text in encryptions.items():
                        if cipher_type != 'original':
                            # Generate both file-based and embedded QR codes
                            qr_path, qr_url = self.qr_service.generate_qr_code(
                                encrypted_text, 
                                f"{content_type}_{cipher_type}_{subscription.user.id}.png"
                            )
                            qr_data_uri = self.qr_service.generate_qr_code_for_email(encrypted_text)
                            qr_codes[content_type][cipher_type] = {
                                'url': qr_url,
                                'data_uri': qr_data_uri
                            }
                
                # Send email notification
                if subscription.email:
                    self._send_daily_email(subscription, content, qr_codes)
                
                # Send SMS notification
                if subscription.phone_number:
                    self._send_daily_sms(subscription, content)
                    
            except Exception as e:
                print(f"Error sending notification to {subscription.user.username}: {e}")
    
    def _send_daily_email(self, subscription, content, qr_codes):
        """Send daily email with encrypted content."""
        subject = "Daily Encrypted Content"
        
        html_content = render_to_string('emails/daily_content.html', {
            'user': subscription.user,
            'content': content,
            'qr_codes': qr_codes,
        })
        
        try:
            if self.email_service.sendgrid_api_key:
                self.email_service._send_with_sendgrid(subscription.email, subject, html_content)
            else:
                self.email_service._send_with_django(subscription.email, subject, html_content)
        except Exception as e:
            print(f"Error sending daily email: {e}")
    
    def _send_daily_sms(self, subscription, content):
        """Send daily SMS with encrypted content."""
        message = "Daily Encrypted Content:\n"
        for content_type, encryptions in content.items():
            message += f"\n{content_type.upper()}:\n"
            for cipher_type, encrypted_text in encryptions.items():
                if cipher_type != 'original':
                    message += f"{cipher_type}: {encrypted_text[:50]}...\n"
        
        try:
            self.sms_service.send_encrypted_content_sms(
                subscription.phone_number, 
                message, 
                "daily"
            )
        except Exception as e:
            print(f"Error sending daily SMS: {e}")
