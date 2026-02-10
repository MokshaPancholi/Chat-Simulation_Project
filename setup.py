#!/usr/bin/env python3
"""
Quick Setup Script for Double-Layer Encryption Chat System
Run this script to verify your setup is correct
"""

import subprocess
import sys
import os


def print_header(text):
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)


def print_step(num, text):
    print(f"\n{'=' * 5} STEP {num}: {text} {'=' * 5}")


def run_command(cmd, description):
    """Run a command and return success status"""
    print(f"\n🔧 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} - SUCCESS")
            if result.stdout:
                print(result.stdout[:500])  # Print first 500 chars
            return True
        else:
            print(f"❌ {description} - FAILED")
            if result.stderr:
                print(f"Error: {result.stderr[:500]}")
            return False
    except Exception as e:
        print(f"❌ {description} - ERROR: {e}")
        return False


def main():
    print_header("🚀 DOUBLE-LAYER ENCRYPTION SYSTEM - SETUP")

    # Step 1: Check Python version
    print_step(1, "Checking Python Version")
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    if version.major >= 3 and version.minor >= 8:
        print("✅ Python version is sufficient (3.8+)")
    else:
        print("❌ Python 3.8 or higher required")
        return False

    # Step 2: Check if in project directory
    print_step(2, "Checking Project Structure")
    required_files = [
        'manage.py',
        'requirements.txt',
        'Chat_Simulation_App/encryption.py',
        'Chat_Simulation_App/mongo_utils.py',
        'Chat_Simulation_App/views.py'
    ]

    all_exist = True
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ Found: {file}")
        else:
            print(f"❌ Missing: {file}")
            all_exist = False

    if not all_exist:
        print("\n⚠️  Some required files are missing!")
        print("Make sure you're in the project root directory.")
        return False

    # Step 3: Install dependencies
    print_step(3, "Installing Python Dependencies")
    if run_command("pip install -r requirements.txt", "Installing packages"):
        print("\n📦 Key packages installed:")
        print("   - Django (Web framework)")
        print("   - pymongo (MongoDB driver)")
        print("   - pycryptodome (DES encryption)")
    else:
        print("\n⚠️  Installation had issues. Try manually:")
        print("   pip install Django pymongo pycryptodome")

    # Step 4: Test imports
    print_step(4, "Testing Module Imports")
    try:
        print("Importing encryption module...")
        from Chat_Simulation_App.encryption import PolyalphabeticEncryption
        print("✅ Encryption module OK")

        print("Importing MongoDB handler...")
        from Chat_Simulation_App.mongo_utils import MongoDBHandler
        print("✅ MongoDB handler OK")

        print("Importing AI analyzer...")
        from Chat_Simulation_App.ai_security_analyzer import AISecurityAnalyzer
        print("✅ AI analyzer OK")

        print("\n✅ All modules imported successfully")
    except ImportError as e:
        print(f"\n❌ Import failed: {e}")
        return False

    # Step 5: Quick encryption test
    print_step(5, "Testing Encryption System")
    try:
        from Chat_Simulation_App.encryption import PolyalphabeticEncryption

        encryptor = PolyalphabeticEncryption()
        test_msg = "Hello World"

        # Encrypt
        encrypted = encryptor.encrypt(test_msg, 0)
        print(f"✅ Encryption: {test_msg} → {encrypted['ciphertext'][:30]}...")

        # Decrypt
        decrypted = encryptor.decrypt(
            encrypted['ciphertext'],
            encrypted['key_index'],
            encrypted['integrity_hash']
        )

        if decrypted == test_msg:
            print(f"✅ Decryption: {encrypted['ciphertext'][:30]}... → {decrypted}")
            print("✅ Double-layer encryption working perfectly!")
        else:
            print(f"❌ Decryption mismatch: expected '{test_msg}', got '{decrypted}'")
            return False

    except Exception as e:
        print(f"❌ Encryption test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

    # Step 6: Check MongoDB configuration
    print_step(6, "Checking MongoDB Configuration")
    try:
        from Chat_Simulation_App.mongo_utils import MongoDBHandler

        db = MongoDBHandler()

        if db.client:
            print("✅ MongoDB connection configured")
            print("   Attempting to connect...")

            stats = db.get_database_stats()
            if stats.get('connected'):
                print(f"✅ Connected to: {stats['database_name']}")
                print(f"   Collection: {stats['collection_name']}")
                print(f"   Messages: {stats['total_messages']}")
            else:
                print("❌ Not connected to MongoDB")
                print("\nℹ️  To connect:")
                print("   1. Create MongoDB Atlas account (free)")
                print("   2. Create a cluster")
                print("   3. Update connection string in mongo_utils.py")
                print("   4. Whitelist your IP address")
        else:
            print("⚠️  MongoDB not connected")
            print("   This is OK for local testing")
            print("   To use cloud storage, configure MongoDB Atlas")

    except Exception as e:
        print(f"⚠️  MongoDB check: {e}")
        print("   Cloud storage not available, but encryption still works")

    # Step 7: Run Django migrations
    print_step(7, "Running Django Migrations")
    run_command("python manage.py migrate", "Database migrations")

    # Final Summary
    print_header("📋 SETUP SUMMARY")

    print("""
✅ Setup Complete! Your system is ready.

🎯 Next Steps:

1. Start the server:
   python manage.py runserver

2. Open browser:
   http://127.0.0.1:8000/

3. Test the chat:
   - Enter usernames (e.g., Alice, Bob)
   - Send messages
   - Toggle encrypted/decrypted view

4. Try API endpoints:
   - /api/send/             (Send message)
   - /api/messages/         (Get messages)
   - /api/statistics/       (System stats)
   - /api/ai-analysis/      (Security analysis)
   - /api/encryption-demo/  (Demo endpoint)

5. Run complete tests:
   python test_complete_system.py

📚 For Your Presentation:

Key Features to Demonstrate:
✓ Double-layer encryption (Polyalphabetic + DES)
✓ 7 rotating keys for enhanced security
✓ SHA-256 integrity verification
✓ Cloud storage (MongoDB Atlas)
✓ AI-powered security analysis
✓ Attack resistance simulation

⚠️  Remember to mention:
- This is for EDUCATIONAL purposes
- Production systems should use AES-256
- DES is demonstrated for learning concepts

🎓 Good luck with your project!
""")

    return True


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n❌ Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Setup failed with error: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)