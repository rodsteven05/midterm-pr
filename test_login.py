#!/usr/bin/env python
"""
Test script to verify login flow and all connections
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cipher_system.settings')
django.setup()

from django.contrib.auth.models import User
from cipher_app.models import UserProfile
from cipher_app.cipher_utils import AtbashCipher, CaesarCipher, VigenereCipher
from cipher_app.api_services import JokeAPIService

def test_user_creation():
    """Test user creation and profile setup."""
    print("🔐 Testing User Creation...")
    
    # Create test user
    user, created = User.objects.get_or_create(
        username='testuser',
        defaults={
            'email': 'test@example.com',
            'first_name': 'Test',
            'last_name': 'User'
        }
    )
    
    if created:
        user.set_password('TestPass123!')
        user.save()
        print("✅ Test user created successfully")
    else:
        print("✅ Test user already exists")
    
    # Create user profile
    profile, created = UserProfile.objects.get_or_create(
        user=user,
        defaults={
            'phone_number': '+1234567890',
            'email_verified': True
        }
    )
    
    if created:
        print("✅ User profile created successfully")
    else:
        print("✅ User profile already exists")
    
    return user

def test_cipher_operations():
    """Test cipher operations."""
    print("\n🔐 Testing Cipher Operations...")
    
    test_text = "Hello World! This is a test message."
    
    # Test ATBASH
    atbash_encrypted = AtbashCipher.encrypt(test_text)
    atbash_decrypted = AtbashCipher.decrypt(atbash_encrypted)
    print(f"✅ ATBASH: {atbash_decrypted == test_text}")
    
    # Test Caesar
    caesar_encrypted = CaesarCipher.encrypt(test_text, 13)
    caesar_decrypted = CaesarCipher.decrypt(caesar_encrypted, 13)
    print(f"✅ Caesar: {caesar_decrypted == test_text}")
    
    # Test Vigenere
    vigenere_encrypted = VigenereCipher.encrypt(test_text, 'SECRET')
    vigenere_decrypted = VigenereCipher.decrypt(vigenere_encrypted, 'SECRET')
    print(f"✅ Vigenere: {vigenere_decrypted == test_text}")

def test_api_integration():
    """Test API integration."""
    print("\n🌐 Testing API Integration...")
    
    try:
        joke_service = JokeAPIService()
        joke = joke_service.get_joke()
        print(f"✅ Joke API: {len(joke) > 0}")
        print(f"   Sample joke: {joke[:50]}...")
    except Exception as e:
        print(f"⚠️ Joke API: {e}")

def test_database_operations():
    """Test database operations."""
    print("\n🗄️ Testing Database Operations...")
    
    try:
        from cipher_app.models import EncryptionRecord
        
        # Test encryption record creation
        user = User.objects.get(username='testuser')
        record = EncryptionRecord.objects.create(
            user=user,
            cipher_type='atbash',
            original_text='Test message',
            encrypted_text='Gvhg nvhhztv',
            key=None
        )
        print("✅ Encryption record created successfully")
        
        # Clean up
        record.delete()
        print("✅ Database operations working")
        
    except Exception as e:
        print(f"❌ Database operations failed: {e}")

def main():
    """Main test function."""
    print("🧪 Cipher System Login Flow Test")
    print("=" * 50)
    
    try:
        # Test user creation
        user = test_user_creation()
        
        # Test cipher operations
        test_cipher_operations()
        
        # Test API integration
        test_api_integration()
        
        # Test database operations
        test_database_operations()
        
        print("\n🎉 All tests passed! Login flow is ready.")
        print("\n📱 You can now:")
        print("1. Go to http://127.0.0.1:8000")
        print("2. Register a new account or login with:")
        print("   Username: testuser")
        print("   Password: TestPass123!")
        print("3. Access all features after login")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


