# test_mongodb_setup.py
"""
Complete MongoDB Setup Test
Run this after setting up MongoDB to verify everything works
"""

print("=" * 60)
print("🔍 MONGODB CONNECTION TEST")
print("=" * 60)

# Test 1: Import modules
print("\n1️⃣ Testing imports...")
try:
    from Chat_Simulation_App.mongo_utils import MongoDBHandler
    from Chat_Simulation_App.encryption import CustomEncryption

    print("   ✅ Modules imported successfully")
except ImportError as e:
    print(f"   ❌ Import error: {e}")
    print("   Make sure you're in the project directory!")
    exit()

# Test 2: Connect to MongoDB
print("\n2️⃣ Testing MongoDB connection...")
try:
    db = MongoDBHandler()
    if db.client:
        print("   ✅ MongoDB connected successfully!")
    else:
        print("   ❌ MongoDB connection failed")
        exit()
except Exception as e:
    print(f"   ❌ Connection error: {e}")
    print("\n   Troubleshooting:")
    print("   - Check your connection string in mongo_utils.py")
    print("   - For Atlas: Verify username, password, and IP whitelist")
    print("   - For Local: Make sure MongoDB service is running")
    exit()

# Test 3: Get database stats
print("\n3️⃣ Testing database operations...")
try:
    stats = db.get_database_stats()
    print(f"   ✅ Database name: {stats.get('database_name', 'N/A')}")
    print(f"   ✅ Collection name: {stats.get('collection_name', 'N/A')}")
    print(f"   ✅ Current message count: {stats.get('total_messages', 0)}")
except Exception as e:
    print(f"   ❌ Database operation error: {e}")

# Test 4: Test encryption
print("\n4️⃣ Testing encryption module...")
try:
    encryptor = CustomEncryption()

    # Test encryption/decryption
    test_message = "Hello MongoDB!"
    encrypted, key_idx = encryptor.encrypt(test_message, 0)
    decrypted = encryptor.decrypt(encrypted, key_idx)

    print(f"   Original:  {test_message}")
    print(f"   Encrypted: {encrypted}")
    print(f"   Decrypted: {decrypted}")

    if decrypted == test_message:
        print("   ✅ Encryption/Decryption working perfectly!")
    else:
        print("   ❌ Encryption mismatch!")
except Exception as e:
    print(f"   ❌ Encryption error: {e}")

# Test 5: Test full workflow (send & receive)
print("\n5️⃣ Testing complete send/receive workflow...")
try:
    # Send a test message
    msg_count = db.get_message_count_for_sender("TestUser")
    encrypted_msg, key_idx = encryptor.encrypt("Test message from setup script", msg_count)

    msg_id = db.save_encrypted_message(
        sender_id="TestUser",
        receiver_id="TestReceiver",
        encrypted_text=encrypted_msg,
        key_index=key_idx
    )

    if msg_id:
        print(f"   ✅ Test message saved with ID: {msg_id}")

        # Retrieve and decrypt
        messages = db.get_messages_for_user("TestReceiver")
        if messages:
            retrieved = messages[-1]  # Get last message
            decrypted = encryptor.decrypt(
                retrieved['encrypted_message'],
                retrieved['key_index']
            )
            print(f"   ✅ Message retrieved and decrypted: {decrypted}")
        else:
            print("   ⚠️ Message saved but retrieval returned empty")
    else:
        print("   ❌ Failed to save test message")

except Exception as e:
    print(f"   ❌ Workflow error: {e}")

# Test 6: Clean up test data
print("\n6️⃣ Cleaning up test data...")
try:
    deleted = db.clear_all_messages()
    print(f"   ✅ Cleaned up {deleted} test message(s)")
except Exception as e:
    print(f"   ⚠️ Cleanup error: {e}")

# Final summary
print("\n" + "=" * 60)
print("📊 SETUP TEST SUMMARY")
print("=" * 60)
print("""
If all tests passed ✅:
  → Your MongoDB setup is complete!
  → You can now run: python manage.py runserver
  → Open browser: http://127.0.0.1:8000/

If any test failed ❌:
  → Check the error messages above
  → Verify MongoDB connection string
  → Make sure MongoDB service is running
  → Check network/firewall settings
""")
print("=" * 60)