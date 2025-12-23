from pymongo import MongoClient
from typing import Dict, Optional

def connect_to_db():
    try:
        # Connect to local MongoDB
        client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=5000)
        
        # Test the connection
        client.server_info()
        print("Successfully connected to local MongoDB!")
        
        # Get or create the database and collection
        db = client['billing_system']
        bills_collection = db['bills']
        
        return bills_collection
    except Exception as e:
        print(f"Error connecting to MongoDB: {e}")
        print("Make sure MongoDB is running locally on port 27017")
        return None

def save_bill(bill_data: Dict) -> bool:
    try:
        collection = connect_to_db()
        if collection is not None:
            result = collection.insert_one(bill_data)
            if result.inserted_id:
                print(f"Bill saved successfully with ID: {result.inserted_id}")
                return True
        return False
    except Exception as e:
        print(f"Error saving bill: {e}")
        return False

def get_bill_by_number(bill_number: str) -> Optional[Dict]:
    try:
        collection = connect_to_db()
        if collection is not None:
            bill = collection.find_one({"bill_no": bill_number})
            if bill:
                print(f"Bill {bill_number} found successfully")
            return bill
        return None
    except Exception as e:
        print(f"Error retrieving bill: {e}")
        return None 