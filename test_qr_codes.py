#!/usr/bin/env python
"""
Test script to verify QR code generation for jokes
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cipher_system.settings')
django.setup()

from cipher_app.api_services import JokeAPIService
from cipher_app.cipher_utils import AtbashCipher, CaesarCipher, VigenereCipher
from cipher_app.notification_services import QRCodeService

def test_complete_workflow():
    """Test the complete joke fetching, encryption, and QR code generation workflow."""
    print("🎭 Testing Complete Joke Workflow...")
    
    try:
        # Fetch a joke
        joke_service = JokeAPIService()
        joke = joke_service.get_joke()
        
        if not joke:
            print("❌ No joke fetched")
            return False
        
        print(f"✅ Joke fetched: {joke[:50]}...")
        
        # Encrypt the joke
        atbash_encrypted = AtbashCipher.encrypt(joke)
        caesar_encrypted = CaesarCipher.encrypt(joke, 13)
        vigenere_encrypted = VigenereCipher.encrypt(joke, 'SECRET')
        
        print("✅ Joke encrypted with all three ciphers")
        
        # Generate QR codes
        qr_service = QRCodeService()
        
        # Original joke QR code
        original_qr_path, original_qr_url = qr_service.generate_qr_code(
            joke,
            "test_original_joke.png"
        )
        print(f"✅ Original joke QR code: {original_qr_path}")
        
        # Encrypted QR codes
        encrypted_qr_codes = {}
        for cipher_type, encrypted_text in [
            ('atbash', atbash_encrypted),
            ('caesar', caesar_encrypted),
            ('vigenere', vigenere_encrypted)
        ]:
            qr_path, qr_url = qr_service.generate_qr_code(
                encrypted_text,
                f"test_{cipher_type}_joke.png"
            )
            encrypted_qr_codes[cipher_type] = qr_path
            print(f"✅ {cipher_type.upper()} QR code: {qr_path}")
        
        print("\n🎉 Complete workflow test successful!")
        print("📱 QR Codes generated:")
        print(f"   • Original joke: {original_qr_path}")
        print(f"   • ATBASH encrypted: {encrypted_qr_codes['atbash']}")
        print(f"   • Caesar encrypted: {encrypted_qr_codes['caesar']}")
        print(f"   • Vigenere encrypted: {encrypted_qr_codes['vigenere']}")
        print("\n📱 Scan any QR code with your phone to view the content!")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def main():
    """Main test function."""
    print("🧪 QR Code Generation Test")
    print("=" * 40)
    
    success = test_complete_workflow()
    
    if success:
        print("\n🎉 All QR codes generated successfully!")
        print("📱 You can now:")
        print("1. Go to http://127.0.0.1:8000")
        print("2. Login to your account")
        print("3. Click 'API Demo' to fetch jokes with QR codes")
        print("4. Scan the original joke QR code to read the joke directly")
        print("5. Scan the encrypted QR codes to see the encrypted content")
    else:
        print("\n⚠️ QR code generation needs attention")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)













