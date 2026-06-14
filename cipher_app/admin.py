from django.contrib import admin
from .models import UserProfile, EncryptionRecord, NotificationSubscription, APILog


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone_number', 'email_verified', 'is_blocked', 'failed_login_attempts']
    list_filter = ['is_blocked', 'email_verified', 'created_at']
    search_fields = ['user__username', 'user__email', 'phone_number']


@admin.register(EncryptionRecord)
class EncryptionRecordAdmin(admin.ModelAdmin):
    list_display = ['user', 'cipher_type', 'created_at']
    list_filter = ['cipher_type', 'created_at']
    search_fields = ['user__username', 'original_text']


@admin.register(NotificationSubscription)
class NotificationSubscriptionAdmin(admin.ModelAdmin):
    list_display = ['user', 'email', 'phone_number', 'is_active']
    list_filter = ['is_active', 'created_at']
    search_fields = ['user__username', 'email']


@admin.register(APILog)
class APILogAdmin(admin.ModelAdmin):
    list_display = ['api_name', 'status_code', 'created_at']
    list_filter = ['api_name', 'status_code', 'created_at']
    search_fields = ['api_name', 'endpoint']

