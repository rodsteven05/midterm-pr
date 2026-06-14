"""
URL patterns for the cipher system.
"""

from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('encrypt/', views.encrypt_text, name='encrypt'),
    path('decrypt/', views.decrypt_text, name='decrypt'),
    path('notifications/', views.manage_notifications, name='notifications'),
    path('history/', views.encryption_history, name='history'),
    path('api-demo/', views.api_demo, name='api_demo'),
    path('api-demo/send-email/', views.send_api_demo_email, name='send_api_demo_email'),
    path('api/daily-content/', views.api_daily_content, name='api_daily_content'),
    path('tasks/trigger-daily/', views.trigger_daily_notifications, name='trigger_daily_notifications'),
    path('send-joke-email/', views.send_joke_email, name='send_joke_email'),
]

