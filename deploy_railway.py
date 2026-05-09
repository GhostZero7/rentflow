#!/usr/bin/env python
"""
Railway deployment script for RentFlow
Run this after deploying to Railway to set up initial data
"""
import os
import django
import sys

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.railway')
django.setup()

from django.contrib.auth import get_user_model
from django.core.management import call_command

User = get_user_model()

def create_superuser():
    """Create superuser if it doesn't exist"""
    username = os.environ.get('DJANGO_SUPERUSER_USERNAME', 'admin')
    email = os.environ.get('DJANGO_SUPERUSER_EMAIL', 'admin@rentflow.app')
    password = os.environ.get('DJANGO_SUPERUSER_PASSWORD')
    
    if not password:
        print("❌ DJANGO_SUPERUSER_PASSWORD environment variable not set")
        return False
    
    if User.objects.filter(username=username).exists():
        print(f"✅ Superuser '{username}' already exists")
        return True
    
    try:
        User.objects.create_superuser(
            username=username,
            email=email,
            password=password
        )
        print(f"✅ Created superuser '{username}'")
        return True
    except Exception as e:
        print(f"❌ Error creating superuser: {e}")
        return False

def load_sample_data():
    """Load sample data if requested"""
    if os.environ.get('LOAD_SAMPLE_DATA', '').lower() == 'true':
        try:
            # Import and run the mockup data loader
            from load_mockup_data import main as load_data
            load_data()
            print("✅ Sample data loaded successfully")
        except Exception as e:
            print(f"❌ Error loading sample data: {e}")

def main():
    """Main deployment setup"""
    print("🚀 Setting up RentFlow on Railway...")
    
    # Run migrations
    print("📦 Running database migrations...")
    call_command('migrate', verbosity=1)
    
    # Collect static files
    print("📁 Collecting static files...")
    call_command('collectstatic', '--noinput', verbosity=1)
    
    # Create superuser
    print("👤 Setting up superuser...")
    create_superuser()
    
    # Load sample data if requested
    load_sample_data()
    
    print("✅ Railway deployment setup complete!")
    print("🌐 Your RentFlow application is ready!")

if __name__ == '__main__':
    main()