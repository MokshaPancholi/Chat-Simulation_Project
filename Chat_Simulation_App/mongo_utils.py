from pymongo import MongoClient
from datetime import datetime
# self.connection_string = "mongodb+srv://Admin:cAnUeNcRpTmYfhacKiNgKeY9uk8@chatapplication-project.qzpwcex.mongodb.net/?appName=chatapplication-project"
# Chat_Simulation_App/mongo_utils.py
from pymongo import MongoClient
from datetime import datetime


class MongoDBHandler:
    """
    Enhanced MongoDB handler for cloud-based encrypted chat storage.
    Includes methods for AI analysis and security monitoring.
    """

    def __init__(self):
        try:
            # MongoDB Atlas connection string
            # REPLACE THIS with your actual connection string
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

    def save_encrypted_message(self, sender_id, receiver_id, encrypted_message, key_index):
        """Save encrypted message to cloud database"""
        if not self.client:
            raise Exception("Database not connected")

        message_doc = {
            'sender_id': sender_id,
            'receiver_id': receiver_id,
            'encrypted_message': encrypted_message,
            'key_index': key_index,
            'timestamp': datetime.now()
        }

        result = self.messages_collection.insert_one(message_doc)
        return result.inserted_id

    def get_conversation(self, sender_id, receiver_id):
        """
        Get all messages between two users (bidirectional).
        Returns messages in chronological order.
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
        NEW: Get all messages from database for AI analysis.
        """
        if not self.client:
            return []

        messages = self.messages_collection.find({})
        return list(messages)

    def get_message_count(self):
        """Get total number of messages (for key rotation)"""
        if not self.client:
            return 0

        return self.messages_collection.count_documents({})

    def get_sender_message_count(self, sender_id):
        """
        NEW: Get message count for specific sender only.
        Used for per-sender key rotation.
        """
        if not self.client:
            return 0

        return self.messages_collection.count_documents({'sender_id': sender_id})

    def clear_all_messages(self):
        """Clear all messages from database"""
        if not self.client:
            return 0

        result = self.messages_collection.delete_many({})
        return result.deleted_count

    def get_database_stats(self):
        """Get database statistics"""
        if not self.client:
            return {
                'connected': False,
                'error': 'Database not connected'
            }

        return {
            'connected': True,
            'database_name': self.db.name,
            'total_messages': self.get_message_count(),
            'cloud_provider': 'MongoDB Atlas',
            'storage_type': 'Cloud NoSQL (Document-based)'
        }

    def get_messages_by_key(self, key_index):
        """
        NEW: Get all messages encrypted with specific key.
        Useful for analyzing key usage patterns.
        """
        if not self.client:
            return []

        messages = self.messages_collection.find({'key_index': key_index})
        return list(messages)

    def get_key_distribution(self):
        """
        NEW: Get distribution of messages across all 7 keys.
        Returns count of messages per key index.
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
        NEW: Get messages within a time range.
        Useful for temporal analysis.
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
        NEW: Analyze ciphertext characteristics.
        Returns statistics about encrypted message lengths and patterns.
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
            'unique_ciphertexts': len(set(msg['encrypted_message'] for msg in all_messages))
        }