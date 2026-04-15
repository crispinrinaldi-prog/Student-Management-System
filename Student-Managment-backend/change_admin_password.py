"""
Quick script to change admin password.
Usage: python change_admin_password.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_enrollment.settings')
django.setup()

from django.contrib.auth.models import User

# Change admin password
admin_username = 'admin'
new_password = 'Admin@Secure2025!'  # Change this to your desired password

try:
    user = User.objects.get(username=admin_username)
    user.set_password(new_password)
    user.save()
    print(f'Password changed successfully for user: {admin_username}')
    print(f'New password: {new_password}')
    print('\nPlease change this password in the script after first login!')
except User.DoesNotExist:
    print(f'User "{admin_username}" not found.')
    print('Available users:')
    for u in User.objects.all():
        print(f'  - {u.username} (staff: {u.is_staff})')

