#!/usr/bin/env python3
"""
Setup Script for Secure Chat Application
Creates User A and User B with authentication
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Chat_Simulator.settings')
django.setup()

from django.contrib.auth.models import User


def create_users():
    """Create User A and User B"""
    print("=" * 70)
    print("🔧 CREATING USERS FOR SECURE CHAT")
    print("=" * 70)

    # Create User A
    print("\n1️⃣ Creating User A...")
    try:
        user_a, created = User.objects.get_or_create(
            username='userA',
            defaults={
                'email': 'usera@example.com',
                'first_name': 'User',
                'last_name': 'A'
            }
        )
        if created:
            user_a.set_password('password123')
            user_a.save()
            print("   ✅ User A created successfully")
            print("   Username: userA")
            print("   Password: password123")
        else:
            print("   ℹ️  User A already exists")
    except Exception as e:
        print(f"   ❌ Error creating User A: {e}")

    # Create User B
    print("\n2️⃣ Creating User B...")
    try:
        user_b, created = User.objects.get_or_create(
            username='userB',
            defaults={
                'email': 'userb@example.com',
                'first_name': 'User',
                'last_name': 'B'
            }
        )
        if created:
            user_b.set_password('password123')
            user_b.save()
            print("   ✅ User B created successfully")
            print("   Username: userB")
            print("   Password: password123")
        else:
            print("   ℹ️  User B already exists")
    except Exception as e:
        print(f"   ❌ Error creating User B: {e}")

    print("\n" + "=" * 70)
    print("✅ USER SETUP COMPLETE")
    print("=" * 70)
    print("\n📝 Login Credentials:")
    print("-" * 70)
    print("User A:")
    print("  Username: userA")
    print("  Password: password123")
    print("\nUser B:")
    print("  Username: userB")
    print("  Password: password123")
    print("-" * 70)
    print("\n🚀 Next Steps:")
    print("1. Start server: python manage.py runserver")
    print("2. Open browser: http://127.0.0.1:8000/")
    print("3. Login as User A or User B")
    print("4. Start secure chatting!")
    print("=" * 70)


if __name__ == '__main__':
    try:
        create_users()
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)