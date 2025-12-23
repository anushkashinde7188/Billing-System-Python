from pymongo import MongoClient
from pprint import pprint

def test_local_database():
    try:
        # Connect to local MongoDB
        client = MongoClient('mongodb://localhost:27017/')
        
        # Send a ping to confirm a successful connection
        client.admin.command('ping')
        print("✅ Successfully connected to local MongoDB!")
        
        # Get the database and collection
        db = client["billing_system"]
        bills_collection = db["bills"]
        
        # Count documents in the collection
        count = bills_collection.count_documents({})
        print(f"\nTotal bills in database: {count}")
        
        # Show all bills
        print("\nAll bills in database:")
        for bill in bills_collection.find():
            pprint(bill)
            print("-" * 50)
            
    except Exception as e:
        print(f"❌ Error connecting to local MongoDB: {e}")
        print("\nTroubleshooting steps:")
        print("1. Make sure MongoDB is installed")
        print("2. Check if MongoDB service is running")
        print("3. Verify MongoDB is running on port 27017")

if __name__ == "__main__":
    test_local_database() 