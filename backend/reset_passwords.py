import os
import sys
import django

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from core.models import User

print("Resetting demo user passwords...\n")

# Reset passwords
for username, password in [('admin', 'admin123'), ('production', 'production123'), ('store', 'store123')]:
    try:
        user = User.objects.get(username=username)
        user.set_password(password)
        user.save()
        print(f"[OK] Password reset for {username} -> {password}")
        print(f"   Check: {user.check_password(password)}")
    except User.DoesNotExist:
        print(f"[ERROR] User {username} not found")

print("\n[OK] All passwords reset!")
print("\nDemo credentials:")
print("  admin / admin123")
print("  production / production123")
print("  store / store123")
