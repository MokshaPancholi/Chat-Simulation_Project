# test_connection.py
from Chat_Simulation_App.mongo_utils import MongoDBHandler

print("Testing MongoDB Atlas connection...")
db = MongoDBHandler()

if db.client:
    print("✅ SUCCESS! MongoDB Atlas connected!")
    stats = db.get_database_stats()
    print(f"Database: {stats.get('database_name')}")
else:
    print("❌ Connection failed. Check your connection string.")