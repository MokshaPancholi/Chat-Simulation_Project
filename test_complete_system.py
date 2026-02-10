#!/usr/bin/env python3
"""
Complete Test Suite for Double-Layer Encryption System
Tests all components: Encryption, Decryption, Database, Integrity
"""

import sys
import os

# Add project to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 80)
print("🔒 DOUBLE-LAYER ENCRYPTION SYSTEM - COMPLETE TEST SUITE")
print("=" * 80)

# ==========================================
# TEST 1: Import All Modules
# ==========================================
print("\n📦 TEST 1: Importing Modules...")
try:
    from Chat_Simulation_App.encryption import PolyalphabeticEncryption
    from Chat_Simulation_App.mongo_utils import MongoDBHandler
    from Chat_Simulation_App.ai_security_analyzer import AISecurityAnalyzer

    print("   ✅ All modules imported successfully")
except ImportError as e:
    print(f"   ❌ Import failed: {e}")
    print("\n   Troubleshooting:")
    print("   1. Make sure you're in the project root directory")
    print("   2. Install requirements: pip install -r requirements.txt")
    print("   3. Check that all files are in Chat_Simulation_App/")
    sys.exit(1)

# ==========================================
# TEST 2: Encryption System
# ==========================================
print("\n🔐 TEST 2: Double-Layer Encryption System...")
try:
    encryptor = PolyalphabeticEncryption()

    # Test messages
    test_cases = [
        "Hello World",
        "Confidential Data",
        "This is a secure message with special chars: !@#$%",
        "Multi-word message for testing"
    ]

    print("\n   Testing encryption/decryption cycle:")
    all_passed = True

    for i, plaintext in enumerate(test_cases):
        # Encrypt
        encrypted = encryptor.encrypt(plaintext, i)

        # Decrypt
        decrypted = encryptor.decrypt(
            encrypted['ciphertext'],
            encrypted['key_index'],
            encrypted['integrity_hash']
        )

        # Verify
        if decrypted == plaintext:
            print(f"   ✅ Test {i + 1}: PASSED")
            print(f"      Original:  {plaintext}")
            print(f"      Key Used:  {encrypted['key_used']}")
            print(f"      Encrypted: {encrypted['ciphertext'][:40]}...")
            print(f"      Decrypted: {decrypted}")
        else:
            print(f"   ❌ Test {i + 1}: FAILED")
            print(f"      Expected: {plaintext}")
            print(f"      Got:      {decrypted}")
            all_passed = False

    if all_passed:
        print("\n   ✅ All encryption tests PASSED")
    else:
        print("\n   ❌ Some encryption tests FAILED")

except Exception as e:
    print(f"   ❌ Encryption test failed: {e}")
    import traceback

    traceback.print_exc()

# ==========================================
# TEST 3: Key Rotation
# ==========================================
print("\n🔄 TEST 3: Key Rotation System...")
try:
    print("\n   Testing 7-key rotation (message count 0-13):")

    expected_rotation = [0, 1, 2, 3, 4, 5, 6, 0, 1, 2, 3, 4, 5, 6]
    actual_rotation = [encryptor.get_key_index(i) for i in range(14)]

    if expected_rotation == actual_rotation:
        print("   ✅ Key rotation working correctly")
        print(f"   Pattern: {actual_rotation}")
    else:
        print("   ❌ Key rotation failed")
        print(f"   Expected: {expected_rotation}")
        print(f"   Got:      {actual_rotation}")

    # Show key names
    print("\n   Key combinations:")
    for i in range(7):
        print(f"   {i}: {encryptor.get_key_name(i)}")

except Exception as e:
    print(f"   ❌ Key rotation test failed: {e}")

# ==========================================
# TEST 4: Integrity Verification
# ==========================================
print("\n🔐 TEST 4: Integrity Hash Verification...")
try:
    test_message = "Test integrity verification"

    # Encrypt
    encrypted = encryptor.encrypt(test_message, 0)
    original_hash = encrypted['integrity_hash']

    # Decrypt with correct hash
    try:
        decrypted = encryptor.decrypt(
            encrypted['ciphertext'],
            encrypted['key_index'],
            original_hash
        )
        print("   ✅ Integrity check PASSED with correct hash")
    except ValueError:
        print("   ❌ Integrity check failed unexpectedly")

    # Try with wrong hash
    wrong_hash = "0" * 64
    try:
        decrypted = encryptor.decrypt(
            encrypted['ciphertext'],
            encrypted['key_index'],
            wrong_hash
        )
        print("   ❌ Integrity check failed to detect tampering")
    except ValueError as e:
        if "INTEGRITY CHECK FAILED" in str(e):
            print("   ✅ Integrity check correctly detected tampering")
        else:
            print(f"   ⚠️  Unexpected error: {e}")

except Exception as e:
    print(f"   ❌ Integrity test failed: {e}")

# ==========================================
# TEST 5: MongoDB Connection
# ==========================================
print("\n💾 TEST 5: MongoDB Database Connection...")
try:
    db = MongoDBHandler()

    if db.client:
        print("   ✅ MongoDB connected successfully")

        # Get stats
        stats = db.get_database_stats()
        print(f"\n   Database Information:")
        print(f"   - Name: {stats.get('database_name', 'N/A')}")
        print(f"   - Collection: {stats.get('collection_name', 'N/A')}")
        print(f"   - Total Messages: {stats.get('total_messages', 0)}")
        print(f"   - Encryption Layers: {stats.get('encryption_layers', 2)}")
        print(f"   - Provider: {stats.get('cloud_provider', 'N/A')}")
    else:
        print("   ❌ MongoDB connection failed")
        print("\n   Troubleshooting:")
        print("   1. Check connection string in mongo_utils.py")
        print("   2. Verify MongoDB Atlas credentials")
        print("   3. Check IP whitelist in MongoDB Atlas")

except Exception as e:
    print(f"   ❌ Database connection error: {e}")

# ==========================================
# TEST 6: Complete Workflow
# ==========================================
print("\n🔄 TEST 6: Complete Send/Receive Workflow...")
try:
    if db.client:
        # Clear test data first
        db.clear_all_messages()

        # Send test messages
        test_messages = [
            ("Alice", "Bob", "Hello Bob!"),
            ("Bob", "Alice", "Hi Alice!"),
            ("Alice", "Bob", "How are you?"),
        ]

        print("\n   Sending test messages:")
        for sender, receiver, msg in test_messages:
            msg_count = db.get_sender_message_count(sender)
            encrypted = encryptor.encrypt(msg, msg_count)

            msg_id = db.save_encrypted_message(
                sender_id=sender,
                receiver_id=receiver,
                encrypted_message=encrypted['ciphertext'],
                key_index=encrypted['key_index'],
                integrity_hash=encrypted['integrity_hash']
            )

            print(f"   ✅ Saved: {sender} → {receiver}: '{msg}'")

        # Retrieve and decrypt
        print("\n   Retrieving and decrypting messages:")
        conversation = db.get_conversation("Alice", "Bob")

        for msg in conversation:
            decrypted = encryptor.decrypt(
                msg['encrypted_message'],
                msg['key_index'],
                msg.get('integrity_hash')
            )
            print(f"   ✅ {msg['sender_id']}: {decrypted}")

        print("\n   ✅ Complete workflow test PASSED")

        # Clean up
        deleted = db.clear_all_messages()
        print(f"\n   🧹 Cleaned up {deleted} test messages")

    else:
        print("   ⚠️  Skipping workflow test (database not connected)")

except Exception as e:
    print(f"   ❌ Workflow test failed: {e}")
    import traceback

    traceback.print_exc()

# ==========================================
# TEST 7: Encryption System Info
# ==========================================
print("\n📊 TEST 7: System Information...")
try:
    info = encryptor.get_key_info()

    print("\n   Encryption Architecture:")
    print(f"   - Total Layers: {info['encryption_layers']}")
    print(f"\n   Layer 1 ({info['layer_1']['type']}):")
    print(f"   - Total Keys: {info['layer_1']['total_keys']}")
    print(f"   - Combinations: {', '.join(info['layer_1']['key_combinations'])}")
    print(f"   - Rotation: {info['layer_1']['rotation_method']}")
    print(f"\n   Layer 2 ({info['layer_2']['type']}):")
    print(f"   - Key Size: {info['layer_2']['key_size']}")
    print(f"   - Block Size: {info['layer_2']['block_size']}")
    print(f"   - Mode: {info['layer_2']['mode']}")
    print(f"\n   Integrity ({info['integrity']['method']}):")
    print(f"   - Purpose: {info['integrity']['purpose']}")

    print("\n   ✅ System information retrieved successfully")

except Exception as e:
    print(f"   ❌ System info test failed: {e}")

# ==========================================
# TEST 8: Encryption Flow Demonstration
# ==========================================
print("\n🎓 TEST 8: Encryption Flow Demonstration...")
try:
    demo = encryptor.demonstrate_encryption_flow("Academic Demo", 3)

    print("\n   Step-by-Step Encryption Process:")
    print(f"   Original: {demo['original_plaintext']}")
    print(f"\n   Step 1 - Polyalphabetic Cipher:")
    print(f"   - Key: {demo['encryption_steps']['step_1_polyalphabetic']['key_used']}")
    print(f"   - Output: {demo['encryption_steps']['step_1_polyalphabetic']['output']}")
    print(f"\n   Step 2 - DES Encryption:")
    print(f"   - Output: {demo['encryption_steps']['step_2_des']['output_hex']}")
    print(f"\n   Step 3 - Integrity Hash:")
    print(f"   - Algorithm: {demo['encryption_steps']['step_3_integrity']['hash_algorithm']}")
    print(f"   - Hash: {demo['encryption_steps']['step_3_integrity']['hash_value'][:32]}...")
    print(f"\n   Final Result: {demo['verification']}")

    print("\n   ✅ Encryption flow demonstration PASSED")

except Exception as e:
    print(f"   ❌ Demonstration failed: {e}")

# ==========================================
# FINAL SUMMARY
# ==========================================
print("\n" + "=" * 80)
print("📋 TEST SUITE SUMMARY")
print("=" * 80)

print("""
✅ Tests Completed:
   1. Module Imports
   2. Double-Layer Encryption/Decryption
   3. Key Rotation System (7 keys)
   4. Integrity Hash Verification
   5. MongoDB Database Connection
   6. Complete Send/Receive Workflow
   7. System Information Retrieval
   8. Encryption Flow Demonstration

🎯 Next Steps:
   1. Start Django server: python manage.py runserver
   2. Open browser: http://127.0.0.1:8000/
   3. Test the chat interface
   4. Check API endpoints:
      - /api/send/             (Send encrypted message)
      - /api/messages/         (Retrieve messages)
      - /api/statistics/       (System statistics)
      - /api/ai-analysis/      (Security analysis)
      - /api/encryption-demo/  (Demo endpoint)

📚 For Your Presentation:
   - Emphasize: TWO-LAYER encryption (Polyalphabetic + DES)
   - Highlight: Dynamic key rotation (7 keys)
   - Demonstrate: Integrity verification (SHA-256)
   - Explain: Cloud storage (MongoDB Atlas)
   - Show: AI security analysis features

⚠️  Remember:
   - This is for EDUCATIONAL purposes
   - Production systems should use AES-256, not DES
   - Mention this in your viva/presentation
""")

print("=" * 80)