#!/usr/bin/env python
"""
Setup script for Cipher System
"""

import os
import sys
import subprocess
import django
from django.core.management import execute_from_command_line

def run_command(command, description):
    """Run a command and handle errors."""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✅ Python {sys.version.split()[0]} detected")

def install_requirements():
    """Install required packages."""
    if not os.path.exists('requirements.txt'):
        print("❌ requirements.txt not found")
        return False
    
    return run_command("pip install -r requirements.txt", "Installing requirements")

def setup_database():
    """Set up the database."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cipher_system.settings')
    django.setup()
    
    print("🔄 Setting up database...")
    try:
        execute_from_command_line(['manage.py', 'migrate'])
        print("✅ Database setup completed")
        return True
    except Exception as e:
        print(f"❌ Database setup failed: {e}")
        return False

def create_superuser():
    """Create a superuser account."""
    print("🔄 Creating superuser account...")
    print("Please enter the following information:")
    
    try:
        execute_from_command_line(['manage.py', 'createsuperuser'])
        print("✅ Superuser created successfully")
        return True
    except Exception as e:
        print(f"❌ Superuser creation failed: {e}")
        return False

def check_redis():
    """Check if Redis is running."""
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        print("✅ Redis is running")
        return True
    except Exception as e:
        print("❌ Redis is not running or not accessible")
        print("Please start Redis server: redis-server")
        return False

def main():
    """Main setup function."""
    print("🚀 Cipher System Setup")
    print("=" * 50)
    
    # Check Python version
    check_python_version()
    
    # Install requirements
    if not install_requirements():
        print("❌ Setup failed at requirements installation")
        sys.exit(1)
    
    # Setup database
    if not setup_database():
        print("❌ Setup failed at database setup")
        sys.exit(1)
    
    # Create superuser
    create_superuser()
    
    # Check Redis
    check_redis()
    
    print("\n🎉 Setup completed successfully!")
    print("\nNext steps:")
    print("1. Start Redis server: redis-server")
    print("2. Start Celery worker: celery -A cipher_system worker --loglevel=info")
    print("3. Start Celery beat: celery -A cipher_system beat --loglevel=info")
    print("4. Start Django server: python manage.py runserver")
    print("5. Open http://127.0.0.1:8000 in your browser")

if __name__ == "__main__":
    main()






