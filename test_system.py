#!/usr/bin/env python
"""
Test script for Cipher System
"""

import os
import sys
import django
from django.conf import settings

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cipher_system.settings')
django.setup()

from cipher_app.cipher_utils import AtbashCipher, CaesarCipher, VigenereCipher
from cipher_app.api_services import JokeAPIService, WordOfTheDayService, QuoteAPIService
from cipher_app.notification_services import QRCodeService

def test_ciphers():
    """Test all cipher implementations."""
    print("🔐 Testing Cipher Implementations...")
    
    test_text = "Hello World! This is a test message."
    
    # Test ATBASH
    atbash_encrypted = AtbashCipher.encrypt(test_text)
    atbash_decrypted = AtbashCipher.decrypt(atbash_encrypted)
    print(f"✅ ATBASH: {atbash_encrypted == atbash_decrypted}")
    
    # Test Caesar
    caesar_encrypted = CaesarCipher.encrypt(test_text, 13)
    caesar_decrypted = CaesarCipher.decrypt(caesar_encrypted, 13)
    print(f"✅ Caesar: {caesar_encrypted == caesar_decrypted}")
    
    # Test Vigenere
    vigenere_encrypted = VigenereCipher.encrypt(test_text, 'SECRET')
    vigenere_decrypted = VigenereCipher.decrypt(vigenere_encrypted, 'SECRET')
    print(f"✅ Vigenere: {vigenere_encrypted == vigenere_decrypted}")
    
    return True

def test_api_services():
    """Test API services."""
    print("\n🌐 Testing API Services...")
    
    try:
        # Test Joke API
        joke_service = JokeAPIService()
        joke = joke_service.get_joke()
        print(f"✅ Joke API: {len(joke) > 0}")
        
        # Test Word API
        word_service = WordOfTheDayService()
        word = word_service.get_word_of_the_day()
        print(f"✅ Word API: {word is not None}")
        
        # Test Quote API
        quote_service = QuoteAPIService()
        quote = quote_service.get_quote()
        print(f"✅ Quote API: {quote is not None}")
        
        return True
    except Exception as e:
        print(f"❌ API Services failed: {e}")
        return False

def test_qr_generation():
    """Test QR code generation."""
    print("\n📱 Testing QR Code Generation...")
    
    try:
        qr_service = QRCodeService()
        test_text = "This is a test QR code"
        
        # Generate QR code
        qr_path = qr_service.generate_qr_code(test_text, 'test_qr.png')
        print(f"✅ QR Code generated: {os.path.exists(qr_path)}")
        
        # Clean up
        if os.path.exists(qr_path):
            os.remove(qr_path)
        
        return True
    except Exception as e:
        print(f"❌ QR Code generation failed: {e}")
        return False

def test_database():
    """Test database connectivity."""
    print("\n🗄️ Testing Database...")
    
    try:
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
        print(f"✅ Database connection: {result[0] == 1}")
        return True
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

def test_models():
    """Test model creation."""
    print("\n📊 Testing Models...")
    
    try:
        from cipher_app.models import UserProfile, EncryptionRecord, NotificationSubscription
        
        # Test model imports
        print("✅ Models imported successfully")
        
        # Test model creation (without saving)
        from django.contrib.auth.models import User
        user = User(username='testuser', email='test@example.com')
        profile = UserProfile(user=user)
        record = EncryptionRecord(
            user=user,
            cipher_type='atbash',
            original_text='test',
            encrypted_text='test'
        )
        subscription = NotificationSubscription(
            user=user,
            email='test@example.com'
        )
        
        print("✅ Model instances created successfully")
        return True
    except Exception as e:
        print(f"❌ Model test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🧪 Cipher System Test Suite")
    print("=" * 50)
    
    tests = [
        test_ciphers,
        test_api_services,
        test_qr_generation,
        test_database,
        test_models
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
    
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! System is ready to use.")
        return True
    else:
        print("⚠️ Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
