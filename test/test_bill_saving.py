from db_handler import save_bill, connect_to_db
from pprint import pprint

def test_save_bill():
    # Test bill data
    test_bill = {
        "bill_no": "TEST001",
        "customer_name": "Test Customer",
        "date": "2024-04-18",
        "items": [
            {
                "name": "Test Item",
                "quantity": 2,
                "price": 100.00
            }
        ],
        "total_amount": 200.00
    }
    
    print("Testing MongoDB connection...")
    collection = connect_to_db()
    if collection is None:
        print("❌ Failed to connect to MongoDB")
        return
    
    print("✅ MongoDB connection successful")
    
    print("\nAttempting to save test bill...")
    success = save_bill(test_bill)
    
    if success:
        print("✅ Test bill saved successfully!")
        
        # Verify the bill was saved
        print("\nVerifying saved bill...")
        saved_bill = collection.find_one({"bill_no": "TEST001"})
        if saved_bill:
            print("✅ Bill found in database:")
            pprint(saved_bill)
        else:
            print("❌ Bill not found in database")
    else:
        print("❌ Failed to save test bill")

if __name__ == "__main__":
    test_save_bill() 