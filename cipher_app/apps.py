"""
App configuration for cipher_app.
"""

from django.apps import AppConfig


class CipherAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cipher_app'
    
    def ready(self):
        import cipher_app.signals

