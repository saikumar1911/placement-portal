import os
import sys
import django
from django.test import Client
from django.conf import settings

sys.path.append(r'c:\Users\yenni\OneDrive\Desktop\placement_portal\placement_portal')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'placement_portal.settings')
django.setup()

print('Django version:', django.get_version())
print('Settings module:', os.environ.get('DJANGO_SETTINGS_MODULE'))
print('Template dirs:', settings.TEMPLATES[0].get('DIRS'))

client = Client()

for url in ['/dashboard/admin-dashboard/', '/dashboard/student-dashboard/']:
    try:
        response = client.get(url)
        print(f'URL {url}: status_code={response.status_code}')
        if response.status_code != 200:
            print('response content:', response.content[:1000])
    except Exception as e:
        print(f'URL {url} FAILED:', type(e).__name__, str(e))
        import traceback
        traceback.print_exc()
