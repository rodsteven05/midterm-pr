#!/usr/bin/env python
"""
Test script to verify API demo functionality
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cipher_system.settings')
django.setup()

from cipher_app.api_services import JokeAPIService

def test_joke_api():
    """Test the joke API service."""
    print("🎭 Testing Joke API Service...")
    
    try:
        joke_service = JokeAPIService()
        joke = joke_service.get_joke()
        
        if joke and len(joke) > 0:
            print(f"✅ Joke fetched successfully!")
            print(f"📝 Joke: {joke}")
            print(f"📊 Length: {len(joke)} characters")
            return True
        else:
            print("❌ No joke received")
            return False
            
    except Exception as e:
        print(f"❌ Error fetching joke: {e}")
        return False

def main():
    """Main test function."""
    print("🧪 API Demo Test")
    print("=" * 30)
    
    success = test_joke_api()
    
    if success:
        print("\n🎉 API Demo is working correctly!")
        print("📱 You can now:")
        print("1. Go to http://127.0.0.1:8000")
        print("2. Login to your account")
        print("3. Click 'API Demo' to fetch random jokes")
        print("4. The jokes will be displayed without encryption")
    else:
        print("\n⚠️ API Demo needs attention")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


