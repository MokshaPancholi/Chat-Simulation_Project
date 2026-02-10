# Chat_Simulation_App/mongo_utils.py
"""
Enhanced MongoDB handler for double-encrypted chat storage.
Now includes integrity hash storage and verification.
"""

from pymongo import MongoClient
from datetime import datetime


class MongoDBHandler:
    """
    Enhanced MongoDB handler for cloud-based double-encrypted chat storage.

    Features:
    - Stores double-encrypted messages (Polyalphabetic + DES)
    - Integrity hash verification (SHA-256)
    - AI security analysis support
    - Key rotation tracking
    """

    def __init__(self):
        try:
            # MongoDB Atlas connection string
            # ⚠️ IMPORTANT: Replace with your actual connection string
            self.connection_string = "mongodb+srv://Admin:cAnUeNcRpTmYfhacKiNgKeY9uk8@chatapplication-project.qzpwcex.mongodb.net/?appName=chatapplication-project"

            self.client = MongoClient(self.connection_string)
            self.db = self.client['secure_chat_db']
            self.messages_collection = self.db['encrypted_messages']

            # Test connection
            self.client.server_info()
            print("✅ MongoDB Connected Successfully!")

        except Exception as e:
            print(f"❌ MongoDB Connection Error: {e}")
            self.client = None

    def save_encrypted_message(self, sender_id, receiver_id, encrypted_message,
                               key_index, integrity_hash=None):
        """
        Save double-encrypted message to cloud database.

        Args:
            sender_id: Message sender
            receiver_id: Message receiver
            encrypted_message: Double-encrypted ciphertext (Poly + DES)
            key_index: Index of polyalphabetic key used
            integrity_hash: SHA-256 hash for integrity verification

        Returns:
            ObjectId: Inserted message ID
        """
        if not self.client:
            raise Exception("Database not connected")

        message_doc = {
            'sender_id': sender_id,
            'receiver_id': receiver_id,
            'encrypted_message': encrypted_message,  # Double-encrypted
            'key_index': key_index,
            'integrity_hash': integrity_hash,  # NEW: For integrity verification
            'timestamp': datetime.now(),
            'encryption_layers': 2  # NEW: Document that this uses double encryption
        }

        result = self.messages_collection.insert_one(message_doc)
        return result.inserted_id

    def get_conversation(self, sender_id, receiver_id):
        """
        Get all messages between two users (bidirectional).
        Returns messages in chronological order.

        Args:
            sender_id: First user
            receiver_id: Second user

        Returns:
            list: Messages with all encryption metadata
        """
        if not self.client:
            return []

        # Get messages in both directions
        messages = self.messages_collection.find({
            '$or': [
                {'sender_id': sender_id, 'receiver_id': receiver_id},
                {'sender_id': receiver_id, 'receiver_id': sender_id}
            ]
        }).sort('timestamp', 1)  # Sort by oldest first

        return list(messages)

    def get_all_messages(self):
        """
        Get all messages from database for AI analysis.

        Returns:
            list: All encrypted messages
        """
        if not self.client:
            return []

        messages = self.messages_collection.find({})
        return list(messages)

    def get_message_count(self):
        """
        Get total number of messages (for statistics).

        Returns:
            int: Total message count
        """
        if not self.client:
            return 0

        return self.messages_collection.count_documents({})

    def get_sender_message_count(self, sender_id):
        """
        Get message count for specific sender only.
        Used for per-sender key rotation.

        Args:
            sender_id: Sender to count messages for

        Returns:
            int: Message count for this sender
        """
        if not self.client:
            return 0

        return self.messages_collection.count_documents({'sender_id': sender_id})

    def clear_all_messages(self):
        """
        Clear all messages from database.

        Returns:
            int: Number of deleted messages
        """
        if not self.client:
            return 0

        result = self.messages_collection.delete_many({})
        return result.deleted_count

    def get_database_stats(self):
        """
        Get comprehensive database statistics.

        Returns:
            dict: Database statistics including encryption info
        """
        if not self.client:
            return {
                'connected': False,
                'error': 'Database not connected'
            }

        # Count messages with integrity hashes
        messages_with_hash = self.messages_collection.count_documents({
            'integrity_hash': {'$exists': True, '$ne': None}
        })

        return {
            'connected': True,
            'database_name': self.db.name,
            'collection_name': self.messages_collection.name,
            'total_messages': self.get_message_count(),
            'messages_with_integrity_hash': messages_with_hash,
            'cloud_provider': 'MongoDB Atlas',
            'storage_type': 'Cloud NoSQL (Document-based)',
            'encryption_layers': 2,
            'encryption_methods': ['Polyalphabetic Cipher', 'DES']
        }

    def verify_message_integrity(self, message_id):
        """
        NEW: Verify message integrity using stored hash.

        Args:
            message_id: MongoDB ObjectId of message

        Returns:
            dict: Verification result
        """
        if not self.client:
            return {'valid': False, 'error': 'Database not connected'}

        from bson.objectid import ObjectId
        import hashlib

        try:
            # Get message
            message = self.messages_collection.find_one({'_id': ObjectId(message_id)})

            if not message:
                return {'valid': False, 'error': 'Message not found'}

            # Check if hash exists
            stored_hash = message.get('integrity_hash')
            if not stored_hash:
                return {'valid': False, 'error': 'No integrity hash stored'}

            # Recompute hash
            current_hash = hashlib.sha256(
                message['encrypted_message'].encode()
            ).hexdigest()

            # Compare
            is_valid = (current_hash == stored_hash)

            return {
                'valid': is_valid,
                'stored_hash': stored_hash,
                'computed_hash': current_hash,
                'message': 'Integrity verified' if is_valid else 'TAMPERING DETECTED!'
            }

        except Exception as e:
            return {'valid': False, 'error': str(e)}

    def get_messages_by_key(self, key_index):
        """
        Get all messages encrypted with specific polyalphabetic key.
        Useful for analyzing key usage patterns.

        Args:
            key_index: Key index (0-6)

        Returns:
            list: Messages using this key
        """
        if not self.client:
            return []

        messages = self.messages_collection.find({'key_index': key_index})
        return list(messages)

    def get_key_distribution(self):
        """
        Get distribution of messages across all 7 polyalphabetic keys.

        Returns:
            dict: Count of messages per key index
        """
        if not self.client:
            return {}

        pipeline = [
            {
                '$group': {
                    '_id': '$key_index',
                    'count': {'$sum': 1}
                }
            },
            {
                '$sort': {'_id': 1}
            }
        ]

        results = self.messages_collection.aggregate(pipeline)
        distribution = {result['_id']: result['count'] for result in results}

        return distribution

    def get_messages_by_timerange(self, start_time=None, end_time=None):
        """
        Get messages within a time range.
        Useful for temporal analysis.

        Args:
            start_time: Start datetime
            end_time: End datetime

        Returns:
            list: Messages in time range
        """
        if not self.client:
            return []

        query = {}
        if start_time or end_time:
            query['timestamp'] = {}
            if start_time:
                query['timestamp']['$gte'] = start_time
            if end_time:
                query['timestamp']['$lte'] = end_time

        messages = self.messages_collection.find(query).sort('timestamp', 1)
        return list(messages)

    def get_ciphertext_statistics(self):
        """
        Analyze ciphertext characteristics.

        Returns:
            dict: Statistics about encrypted messages
        """
        if not self.client:
            return {}

        all_messages = self.get_all_messages()

        if not all_messages:
            return {
                'total_messages': 0,
                'avg_ciphertext_length': 0,
                'min_length': 0,
                'max_length': 0
            }

        lengths = [len(msg['encrypted_message']) for msg in all_messages]

        return {
            'total_messages': len(all_messages),
            'avg_ciphertext_length': sum(lengths) / len(lengths),
            'min_length': min(lengths),
            'max_length': max(lengths),
            'unique_ciphertexts': len(set(msg['encrypted_message'] for msg in all_messages)),
            'encryption_type': 'Double-Layer (Polyalphabetic + DES)'
        }

    def get_encryption_summary(self):
        """
        NEW: Get summary of encryption techniques used.

        Returns:
            dict: Encryption system summary
        """
        if not self.client:
            return {}

        key_dist = self.get_key_distribution()

        return {
            'total_messages': self.get_message_count(),
            'encryption_system': {
                'layer_1': 'Polyalphabetic Cipher (7 rotating keys)',
                'layer_2': 'DES (Data Encryption Standard)',
                'integrity': 'SHA-256 Hash Verification'
            },
            'key_rotation': key_dist,
            'security_features': [
                'Confidentiality (double encryption)',
                'Integrity (hash verification)',
                'Dynamic key rotation'
            ]
        }


# ==========================================
# Testing Code
# ==========================================
if __name__ == "__main__":
    print("=" * 60)
    print("MONGODB HANDLER TEST")
    print("=" * 60)

    # Initialize handler
    db = MongoDBHandler()

    if db.client:
        print("\n✅ Database connected successfully!")

        # Get stats
        stats = db.get_database_stats()
        print(f"\nDatabase: {stats['database_name']}")
        print(f"Collection: {stats['collection_name']}")
        print(f"Total Messages: {stats['total_messages']}")
        print(f"Encryption Layers: {stats['encryption_layers']}")
        print(f"Methods: {', '.join(stats['encryption_methods'])}")

        # Get encryption summary
        summary = db.get_encryption_summary()
        print(f"\n🔒 Encryption System:")
        for layer, method in summary['encryption_system'].items():
            print(f"   {layer}: {method}")
    else:
        print("\n❌ Database connection failed!")

    print("\n" + "=" * 60)