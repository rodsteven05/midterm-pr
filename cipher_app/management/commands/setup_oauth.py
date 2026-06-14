"""
Management command to set up OAuth providers.
"""

from django.core.management.base import BaseCommand
from django.contrib.sites.models import Site
from allauth.socialaccount.models import SocialApp


class Command(BaseCommand):
    help = 'Set up OAuth providers for Google and Facebook'

    def handle(self, *args, **options):
        # Get or create the site
        site, created = Site.objects.get_or_create(
            id=1,
            defaults={
                'domain': 'localhost:8000',
                'name': 'Cipher System'
            }
        )
        
        if created:
            self.stdout.write(
                self.style.SUCCESS('Created site: localhost:8000')
            )
        else:
            self.stdout.write(
                self.style.SUCCESS('Site already exists: localhost:8000')
            )

        # Create Google OAuth app
        google_app, created = SocialApp.objects.get_or_create(
            provider='google',
            defaults={
                'name': 'Google',
                'client_id': 'your-google-client-id',
                'secret': 'your-google-client-secret',
            }
        )
        
        if created:
            self.stdout.write(
                self.style.SUCCESS('Created Google OAuth app')
            )
        else:
            self.stdout.write(
                self.style.SUCCESS('Google OAuth app already exists')
            )
        
        google_app.sites.add(site)

        # Create Facebook OAuth app
        facebook_app, created = SocialApp.objects.get_or_create(
            provider='facebook',
            defaults={
                'name': 'Facebook',
                'client_id': 'your-facebook-app-id',
                'secret': 'your-facebook-app-secret',
            }
        )
        
        if created:
            self.stdout.write(
                self.style.SUCCESS('Created Facebook OAuth app')
            )
        else:
            self.stdout.write(
                self.style.SUCCESS('Facebook OAuth app already exists')
            )
        
        facebook_app.sites.add(site)

        self.stdout.write(
            self.style.SUCCESS('OAuth providers set up successfully!')
        )
        self.stdout.write(
            self.style.WARNING('Remember to update the OAuth credentials in the admin panel!')
        )

