"""
Development settings — local machine only.
"""
from .base import *

DEBUG = True

ALLOWED_HOSTS = ['*']

INSTALLED_APPS += ['debug_toolbar']

MIDDLEWARE += ['debug_toolbar.middleware.DebugToolbarMiddleware']

INTERNAL_IPS = ['127.0.0.1']

# Override DB for local dev (can also use .env)
DATABASES['default']['HOST'] = config('DB_HOST', default='localhost')

# Emails go to console in development
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# Relaxed CORS for local frontend development
CORS_ALLOW_ALL_ORIGINS = True
