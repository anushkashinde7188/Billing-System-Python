# MyBill Book - Retail Billing System

A modern, feature-rich retail billing system built with Python and Tkinter, featuring MongoDB integration, PDF generation, and email functionality.

## Features

- **Modern GUI Interface**
  - Clean, intuitive design
  - Responsive layout
  - Fullscreen support (F11 to toggle)
  - Dark theme with modern styling
  - CustomTkinter rounded buttons & frames (Phase 1)

- **Customer Management**
  - Customer details tracking
  - Bill number generation
  - Bill history search

- **Product Categories**
  - Cosmetics
  - Grocery
  - Cold Drinks
  - Each category with its own tax rate

- **Bill Generation**
  - Real-time bill preview
  - Automatic tax calculation
  - Category-wise totals
  - PDF generation
  - Email sending capability

- **Database Integration**
  - MongoDB for data storage
  - Bill history tracking
  - Quick bill retrieval

## MongoDB Setup and Connection

### Installing MongoDB

1. Download MongoDB Community Server:
   - Visit [MongoDB Download Center](https://www.mongodb.com/try/download/community)
   - Download the appropriate version for your operating system
   - Follow the installation instructions for your platform

2. Start MongoDB Service:
   - Windows:
     ```bash
     # Start MongoDB service
     net start MongoDB
     ```
   - Linux:
     ```bash
     # Start MongoDB service
     sudo systemctl start mongod
     ```
   - macOS:
     ```bash
     # Start MongoDB service
     brew services start mongodb-community
     ```

3. Verify MongoDB Installation:
   ```bash
   # Open MongoDB shell
   mongosh
   # Check if connected
   db.version()
   ```

### Connecting to Local MongoDB

1. The application automatically connects to the local MongoDB instance on startup
2. Default connection settings:
   - Host: localhost
   - Port: 27017
   - Database: billing_system
   - Collection: bills

3. If you need to change the connection settings:
   - Create a `.env` file in the project root
   - Add MongoDB configuration:
   ```
   MONGODB_HOST=localhost
   MONGODB_PORT=27017
   MONGODB_DB=billing_system
   MONGODB_COLLECTION=bills
   ```

4. Troubleshooting Connection Issues:
   - Ensure MongoDB service is running
   - Check if the port 27017 is not blocked
   - Verify MongoDB installation
   - Check MongoDB logs for errors

### MongoDB Data Structure

The application uses the following data structure in MongoDB:

```json
{
  "bill_no": "1234",
  "customer_name": "John Doe",
  "phone": "1234567890",
  "items": [
    {
      "product": "Bath Soap",
      "qty": 2,
      "price": 80
    }
  ],
  "total": 80,
  "tax": 4,
  "grand_total": 84,
  "date": "2024-03-18 12:00:00"
}
```

## Prerequisites

- Python 3.8 or higher
- MongoDB installed and running locally
- Required Python packages (listed in requirements.txt)

## Installation

1. Download the project files to your local machine

2. Install dependencies:
```bash
pip install -r requirements.txt
pip install customtkinter bcrypt  # if not already resolved
```

3. Set up environment variables:
   - Create a `.env` file in the project root
   - Add your email configuration:
```
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USER=your-email@gmail.com
EMAIL_PASSWORD=your-app-password
```

## Project Structure

```
billing_system/
├── main.py                 # Application entry point
├── requirements.txt        # Project dependencies
├── .env                    # Environment variables
├── billicon.ico           # Application icon
├── bills/                 # Generated PDF bills
├── src/
│   ├── database/          # Database operations
│   │   ├── db_handler.py
│   │   ├── customer_manager.py
│   │   └── product_manager.py
│   ├── email/            # Email functionality
│   │   └── email_sender.py
│   ├── gui/              # GUI components
│   │   ├── billing_system.py
│   │   ├── email_window.py
│   │   ├── customer_window.py
│   │   ├── product_window.py
│   │   └── sales_window.py
│   ├── pdf/              # PDF generation
│   │   └── pdf_generator.py
│   └── analytics/        # Sales analytics
│       └── sales_analyzer.py
└── test/                 # Test files
    ├── test_bill_printing.py
    ├── test_bill_saving.py
    └── test_local_db.py
```

## Usage

1. Start the application (launches login first):
```bash
python main.py
```
  - Register a user if none exists
  - Login with email + password (bcrypt hashed)
  - Use dashboard buttons to navigate (Add Product / Manage Products / Create Bill / Logout)

2. Using the Billing System:
   - Enter customer details (name and phone number)
   - Add items by entering quantities in respective fields
   - Click "Calculate Total" to see the totals
   - Click "Generate Bill" to create the bill
   - Use the following options:
     - "Print Bill" to generate PDF
     - "Send Email" to email the bill
     - "Clear All" to start a new bill
     - "Search" to find previous bills

3. Keyboard Shortcuts:
   - F11: Toggle fullscreen
   - Escape: Exit fullscreen

## Features in Detail

### Customer Management
- Automatic bill number generation
- Customer details validation
- Bill history search by bill number

### Product Management
- Three main categories with different tax rates
- Real-time quantity validation
- Automatic price calculation

### Bill Generation
- Detailed bill preview
- Category-wise tax calculation
- PDF generation with professional formatting
- Email integration for bill delivery

### Database Features
- Automatic bill saving
- Bill history tracking
- Quick bill retrieval
- Data persistence

## Support

For support or questions, please contact the project maintainers.

## Acknowledgments

- ReportLab for PDF generation
- PyMongo for MongoDB integration
- Tkinter for GUI development 

## Phase 1 Additions

Root modules added:
```
auth.py            # Login/Register
dashboard.py       # Dashboard + analytics
add_product.py     # Create products
manage_products.py # List/update/delete products
simple_edit.py     # Quick edit by _id
billing.py         # Cart, bill save, PDF, email
database.py        # MongoDB abstraction
email_service.py   # Gmail SMTP sending
utils.py           # Hashing, bill numbers
```

MongoDB collections now used:
```
users: { name, email, password_hash }
products: { name, price, category, created_at }
bills: { bill_no, date, customer_name, phone, email, items[], grand_total }
```

Environment variables (.env):
```
MONGO_URI=mongodb://localhost:27017
MONGO_DB_NAME=billing_system
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USER=your-email@gmail.com
EMAIL_PASSWORD=your-app-password
```

Troubleshooting:
- Install missing GUI deps: `pip install customtkinter bcrypt`
- Ensure MongoDB service is running
- Gmail requires App Password (2FA enabled)
- Refresh products if newly added don't appear in billing combo box

Future Enhancements (later phases): charts, roles, inventory, improved PDF branding.