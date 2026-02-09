"""
WSGI config for vplan2026 project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'vplan2026.settings')

application = get_wsgi_application()
