from pdf_generator import create_bill_pdf
from datetime import datetime
import traceback
import os

def test_bill_printing():
    try:
        print("Starting bill printing test...")
        
        # Create sample bill data
        test_bill = {
            "bill_no": "TEST002",
            "date": datetime.now().strftime("%Y-%m-%d"),
            "customer_name": "Test Customer",
            "phone": "1234567890",
            "items": [
                {
                    "product": "Test Product 1",
                    "qty": 2,
                    "price": 100.00
                },
                {
                    "product": "Test Product 2",
                    "qty": 1,
                    "price": 150.00
                }
            ],
            "total": 350.00,
            "tax": 17.50,
            "grand_total": 367.50
        }
        
        print("Bill data prepared...")
        print(f"Bill details: {test_bill}")
        
        # Create bills directory if it doesn't exist
        if not os.path.exists('bills'):
            os.makedirs('bills')
            print("Created bills directory")
        
        # Try to create PDF
        print("\nAttempting to create bill PDF...")
        pdf_path = create_bill_pdf(test_bill, f"bill_{test_bill['bill_no']}.pdf")
        
        if pdf_path:
            print(f"✅ Bill PDF created successfully!")
            print(f"PDF saved at: {pdf_path}")
            
            # Verify file exists
            if os.path.exists(pdf_path):
                print(f"✅ PDF file verified at location")
                print(f"File size: {os.path.getsize(pdf_path)} bytes")
            else:
                print("❌ PDF file not found at specified location")
        else:
            print("❌ Failed to create bill PDF")
            
    except Exception as e:
        print("❌ Error during bill printing test:")
        print(f"Error type: {type(e).__name__}")
        print(f"Error message: {str(e)}")
        print("\nTraceback:")
        traceback.print_exc()

if __name__ == "__main__":
    test_bill_printing() 