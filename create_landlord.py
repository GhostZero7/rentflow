#!/usr/bin/env python
"""Create landlord profile for admin user"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
django.setup()

from django.contrib.auth import get_user_model
from apps.users.models import Landlord

User = get_user_model()

try:
    user = User.objects.get(username='admin')
    landlord, created = Landlord.objects.get_or_create(
        user=user,
        defaults={
            'business_name': 'Demo Properties',
            'phone_number': '+260977123456',
            'country': 'Zambia',
            'currency': 'ZMW'
        }
    )
    
    if created:
        print('✓ Landlord profile created successfully!')
    else:
        print('✓ Landlord profile already exists')
    
    print(f'\nLogin credentials:')
    print(f'  Username: admin')
    print(f'  Password: admin123')
    print(f'\nBusiness: {landlord.business_name}')
    print(f'Currency: {landlord.currency}')
    
except User.DoesNotExist:
    print('✗ Admin user not found. Please create superuser first.')
except Exception as e:
    print(f'✗ Error: {e}')
