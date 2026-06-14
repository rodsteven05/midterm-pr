#!/usr/bin/env python
"""
Startup script for Cipher System
"""

import os
import sys
import subprocess
import time
import signal
from threading import Thread

def run_command(command, name):
    """Run a command in a separate thread."""
    def target():
        try:
            print(f"Starting {name}...")
            process = subprocess.Popen(command, shell=True)
            process.wait()
        except KeyboardInterrupt:
            print(f"Stopping {name}...")
            process.terminate()
    
    thread = Thread(target=target)
    thread.daemon = True
    thread.start()
    return thread

def check_redis():
    """Check if Redis is running."""
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        return True
    except:
        return False

def main():
    """Main startup function."""
    print("Cipher System Startup")
    print("=" * 50)
    
    # Check Redis
    if not check_redis():
        print("Redis is not running. Please start Redis first:")
        print("  redis-server")
        sys.exit(1)
    
    print("Redis is running")
    
    # Start services
    services = [
        ("celery -A cipher_system worker --loglevel=info", "Celery Worker"),
        ("celery -A cipher_system beat --loglevel=info", "Celery Beat"),
        ("python manage.py runserver", "Django Server")
    ]
    
    threads = []
    for command, name in services:
        thread = run_command(command, name)
        threads.append(thread)
        time.sleep(2)  # Give each service time to start
    
    print("\nAll services started!")
    print("Open http://127.0.0.1:8000 in your browser")
    print("Press Ctrl+C to stop all services")
    
    try:
        # Keep main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n⏹️ Shutting down services...")
        sys.exit(0)

if __name__ == "__main__":
    main()











