"""
WSGI config for placement_portal project.
It exposes the WSGI callable as a module-level variable named ``application``.
"""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'placement_portal.settings')

# ✅ For Vercel - use 'app' variable
app = get_wsgi_application()
application = app