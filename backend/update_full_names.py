import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()

from core.models import User

print("Updating full names...\n")

updates = [
    ('admin', 'System Administrator'),
    ('production', 'Production Manager'),
    ('store', 'Store Keeper'),
]

for username, full_name in updates:
    try:
        user = User.objects.get(username=username)
        user.full_name = full_name
        user.save()
        print(f"[OK] Updated {username} -> {full_name}")
    except User.DoesNotExist:
        print(f"[ERROR] User {username} not found")

print("\n[OK] All full names updated!")
