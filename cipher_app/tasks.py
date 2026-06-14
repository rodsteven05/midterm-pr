"""
Celery tasks for automated daily content generation and notifications.
"""

from celery import shared_task
from django.utils import timezone
from .notification_services import DailyContentService
from .models import UserProfile
from datetime import datetime, timedelta


@shared_task
def send_daily_notifications():
    """Send daily notifications to all subscribed users."""
    try:
        service = DailyContentService()
        service.send_daily_notifications()
        return "Daily notifications sent successfully"
    except Exception as e:
        return f"Error sending daily notifications: {str(e)}"


@shared_task
def unblock_users():
    """Unblock users whose block period has expired."""
    try:
        now = timezone.now()
        blocked_users = UserProfile.objects.filter(
            is_blocked=True,
            blocked_until__lte=now
        )
        
        count = 0
        for profile in blocked_users:
            profile.is_blocked = False
            profile.failed_login_attempts = 0
            profile.blocked_until = None
            profile.save()
            count += 1
        
        return f"Unblocked {count} users"
    except Exception as e:
        return f"Error unblocking users: {str(e)}"


@shared_task
def cleanup_old_records():
    """Clean up old encryption records and QR codes."""
    try:
        from django.utils import timezone
        from datetime import timedelta
        import os
        
        # Delete records older than 30 days
        cutoff_date = timezone.now() - timedelta(days=30)
        old_records = EncryptionRecord.objects.filter(created_at__lt=cutoff_date)
        
        # Delete associated QR code files
        for record in old_records:
            if record.qr_code_path:
                try:
                    if os.path.exists(record.qr_code_path):
                        os.remove(record.qr_code_path)
                except Exception as e:
                    print(f"Error deleting QR code file: {e}")
        
        count = old_records.count()
        old_records.delete()
        
        return f"Cleaned up {count} old records"
    except Exception as e:
        return f"Error cleaning up records: {str(e)}"


@shared_task
def test_api_connectivity():
    """Test API connectivity and log results."""
    try:
        from .api_services import JokeAPIService, WordOfTheDayService, QuoteAPIService
        
        results = {}
        
        # Test joke API
        joke_service = JokeAPIService()
        joke = joke_service.get_joke()
        results['joke_api'] = 'success' if joke else 'failed'
        
        # Test word API
        word_service = WordOfTheDayService()
        word = word_service.get_word_of_the_day()
        results['word_api'] = 'success' if word else 'failed'
        
        # Test quote API
        quote_service = QuoteAPIService()
        quote = quote_service.get_quote()
        results['quote_api'] = 'success' if quote else 'failed'
        
        return f"API connectivity test results: {results}"
    except Exception as e:
        return f"Error testing API connectivity: {str(e)}"

