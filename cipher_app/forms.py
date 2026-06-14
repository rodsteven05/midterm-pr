"""
Forms for the cipher system.
"""

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.validators import RegexValidator, MinLengthValidator
import re


class UserRegistrationForm(forms.Form):
    """Custom user registration form with validation."""
    
    username = forms.CharField(
        max_length=150,
        validators=[
            MinLengthValidator(6, message="Username must be at least 6 characters long."),
            RegexValidator(
                regex=r'^[a-zA-Z0-9_]+$',
                message="Username can only contain letters, numbers, and underscores."
            )
        ],
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter username (min 6 characters)'
        })
    )
    
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter email address'
        })
    )
    
    password = forms.CharField(
        min_length=8,
        validators=[
            MinLengthValidator(8, message="Password must be at least 8 characters long."),
            RegexValidator(
                regex=r'^(?=.*[a-zA-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]',
                message="Password must contain at least one letter, one number, and one special character."
            )
        ],
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter password (min 8 chars, must include letters, numbers, and special chars)'
        })
    )
    
    password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm password'
        })
    )
    
    phone_number = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter phone number (optional)'
        })
    )
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Username already exists.")
        return username
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Email already exists.")
        return email
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')
        
        if password and password_confirm and password != password_confirm:
            raise forms.ValidationError("Passwords do not match.")
        
        return cleaned_data


class LoginForm(forms.Form):
    """User login form."""
    
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter username'
        })
    )
    
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter password'
        })
    )


class EncryptionForm(forms.Form):
    """Form for text encryption/decryption."""
    
    CIPHER_CHOICES = [
        ('atbash', 'ATBASH'),
        ('caesar', 'Caesar'),
        ('vigenere', 'Vigenere'),
    ]
    
    text = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 5,
            'placeholder': 'Enter text to encrypt/decrypt'
        })
    )
    
    cipher_type = forms.ChoiceField(
        choices=CIPHER_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-control'
        })
    )
    
    key = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter key (required for Caesar and Vigenere)'
        })
    )
    
    def clean_key(self):
        cipher_type = self.cleaned_data.get('cipher_type')
        key = self.cleaned_data.get('key')
        
        if cipher_type == 'caesar':
            if not key:
                raise forms.ValidationError("Key is required for Caesar cipher.")
            try:
                shift = int(key)
                if not (1 <= shift <= 25):
                    raise forms.ValidationError("Caesar cipher key must be between 1 and 25.")
            except ValueError:
                raise forms.ValidationError("Caesar cipher key must be a number.")
        
        elif cipher_type == 'vigenere':
            if not key:
                raise forms.ValidationError("Key is required for Vigenere cipher.")
            if not re.match(r'^[a-zA-Z]+$', key):
                raise forms.ValidationError("Vigenere cipher key must contain only letters.")
        
        return key


class NotificationForm(forms.Form):
    """Form for notification subscription management."""
    
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter email address'
        })
    )
    
    phone_number = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter phone number (optional)'
        })
    )
    
    is_active = forms.BooleanField(
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )

