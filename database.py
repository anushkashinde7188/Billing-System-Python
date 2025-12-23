"""MongoDB database helper for Phase 1 Billing System.
Collections:
 - users: { name, email, password_hash }
 - products: { name, price, category }
 - bills: { bill_no, date, customer_name, phone, email, items[], grand_total }
"""
from __future__ import annotations
import os
from datetime import datetime
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.collection import Collection
from bson import ObjectId

load_dotenv()

DEFAULT_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DEFAULT_DB_NAME = os.getenv("MONGO_DB_NAME", "billing_system")


EXTENDED_CATEGORIES = [
    "Grains & Rice","Pulses & Dal","Sugar & Sweeteners","Salt, Oil & Spices",
    "Snacks & Biscuits","Dairy Products","Bakery Items","Chocolates & Sweets",
    "Cleaning Supplies","Personal Care","Vegetables","Fruits",
    "Packaged Food","Beverages","Others"
]

# SAMPLE PRODUCTS (for manual seeding):
# [
#   {"name": "Rice 5kg", "price": 12.5, "category": "Grocery"},
#   {"name": "Tomato (1kg)", "price": 2.1, "category": "Vegetables"},
#   {"name": "Apple (1kg)", "price": 3.4, "category": "Fruits"},
#   {"name": "Milk 1L", "price": 1.2, "category": "Dairy"},
#   {"name": "Chips Pack", "price": 0.9, "category": "Snacks"},
#   {"name": "Cola 1.5L", "price": 1.5, "category": "Beverages"},
#   {"name": "Shampoo 250ml", "price": 4.8, "category": "Personal Care"},
#   {"name": "Detergent 1kg", "price": 3.9, "category": "Household Items"},
#   {"name": "Bread Loaf", "price": 1.1, "category": "Bakery"},
#   {"name": "Gift Wrap", "price": 0.7, "category": "Others"}
# ]

class Database:
    _instance: Optional["Database"] = None

    def __init__(self, uri: str = DEFAULT_URI, db_name: str = DEFAULT_DB_NAME):
        self.client = MongoClient(uri)
        self.db = self.client[db_name]
        self.users: Collection = self.db["users"]
        self.products: Collection = self.db["products"]
        self.bills: Collection = self.db["bills"]
        self._ensure_indexes()

    @classmethod
    def get(cls) -> "Database":
        if cls._instance is None:
            cls._instance = Database()
        return cls._instance

    def _ensure_indexes(self) -> None:
        self.users.create_index("email", unique=True)
        self.products.create_index("name")
        self.bills.create_index("bill_no", unique=True)
        self.bills.create_index("date")

    # User operations
    def create_user(self, name: str, email: str, password_hash: str) -> Dict[str, Any]:
        if self.users.find_one({"email": email}):
            return {"ok": False, "error": "Email already registered"}
        self.users.insert_one({"name": name, "email": email, "password_hash": password_hash})
        return {"ok": True}

    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        return self.users.find_one({"email": email})

    # Product operations
    def create_product(self, name_or_doc, price=None, category=None):
        # Accept flexible signatures
        if isinstance(name_or_doc, dict):
            doc = name_or_doc
        else:
            doc = {"name": name_or_doc, "price": price, "category": category}
        if doc.get("category") not in EXTENDED_CATEGORIES:
            doc["category"] = "Others"
        return self._products().insert_one(doc)

    def update_product(self, prod_id, fields: dict):
        return self._products().update_one({"_id": prod_id}, {"$set": fields})

    def delete_product(self, prod_id):
        return self._products().delete_one({"_id": prod_id})

    def list_products(self, category=None):
        q = {} if not category else {"category": category}
        return list(self._products().find(q, {"name":1,"price":1,"category":1}))

    def _products(self):
        # existing internal collection getter
        return self.db.get_collection("products")

    def seed_products(self):
        coll = self._products()
        existing = { (p["name"], p.get("category")) for p in coll.find({}, {"name":1,"category":1}) }
        seed = [
            # Grains & Rice
            ("Basmati Rice", 120.0, "Grains & Rice"),
            ("Kolam Rice", 90.0, "Grains & Rice"),
            ("Sona Masoori Rice", 85.0, "Grains & Rice"),
            ("Brown Rice", 140.0, "Grains & Rice"),
            ("Wheat Flour (Atta)", 55.0, "Grains & Rice"),
            ("Maida", 48.0, "Grains & Rice"),
            ("Suji / Rava", 46.0, "Grains & Rice"),
            ("Poha", 42.0, "Grains & Rice"),
            ("Dalia", 50.0, "Grains & Rice"),
            # Pulses & Dal
            ("Toor Dal", 130.0, "Pulses & Dal"),
            ("Moong Dal", 125.0, "Pulses & Dal"),
            ("Chana Dal", 95.0, "Pulses & Dal"),
            ("Urad Dal", 118.0, "Pulses & Dal"),
            ("Masoor Dal", 110.0, "Pulses & Dal"),
            ("Rajma", 135.0, "Pulses & Dal"),
            ("Kabuli Chana", 140.0, "Pulses & Dal"),
            ("Green Peas (Dry)", 120.0, "Pulses & Dal"),
            # Sugar & Sweeteners
            ("Sugar", 45.0, "Sugar & Sweeteners"),
            ("Brown Sugar", 70.0, "Sugar & Sweeteners"),
            ("Jaggery", 65.0, "Sugar & Sweeteners"),
            ("Honey", 150.0, "Sugar & Sweeteners"),
            # Salt, Oil & Spices (Oils)
            ("Sunflower Oil", 165.0, "Salt, Oil & Spices"),
            ("Groundnut Oil", 180.0, "Salt, Oil & Spices"),
            ("Mustard Oil", 170.0, "Salt, Oil & Spices"),
            ("Olive Oil", 450.0, "Salt, Oil & Spices"),
            ("Sesame Oil", 220.0, "Salt, Oil & Spices"),
            ("Coconut Oil", 210.0, "Salt, Oil & Spices"),
            # Salt, Oil & Spices (Spices)
            ("Turmeric", 55.0, "Salt, Oil & Spices"),
            ("Red Chili Powder", 95.0, "Salt, Oil & Spices"),
            ("Coriander Powder", 70.0, "Salt, Oil & Spices"),
            ("Garam Masala", 120.0, "Salt, Oil & Spices"),
            ("Jeera", 150.0, "Salt, Oil & Spices"),
            ("Black Pepper", 380.0, "Salt, Oil & Spices"),
            ("Cardamom", 900.0, "Salt, Oil & Spices"),
            ("Cinnamon", 420.0, "Salt, Oil & Spices"),
            ("Cloves", 800.0, "Salt, Oil & Spices"),
            ("Hing", 1600.0, "Salt, Oil & Spices"),
            ("Mustard Seeds", 95.0, "Salt, Oil & Spices"),
            # Snacks & Biscuits
            ("Parle-G", 10.0, "Snacks & Biscuits"),
            ("Marie Gold", 30.0, "Snacks & Biscuits"),
            ("Good Day", 35.0, "Snacks & Biscuits"),
            ("Chips (Lays)", 20.0, "Snacks & Biscuits"),
            ("Namkeen Mixture", 60.0, "Snacks & Biscuits"),
            ("Popcorn", 35.0, "Snacks & Biscuits"),
            # Dairy Products
            ("Milk", 26.0, "Dairy Products"),
            ("Curd", 30.0, "Dairy Products"),
            ("Paneer", 320.0, "Dairy Products"),
            ("Butter", 520.0, "Dairy Products"),
            ("Ghee", 650.0, "Dairy Products"),
            ("Cheese", 420.0, "Dairy Products"),
            # Bakery Items
            ("Bread", 35.0, "Bakery Items"),
            ("Buns", 25.0, "Bakery Items"),
            ("Pav", 30.0, "Bakery Items"),
            ("Rusk", 55.0, "Bakery Items"),
            ("Cakes", 300.0, "Bakery Items"),
            # Chocolates & Sweets
            ("Dairy Milk", 45.0, "Chocolates & Sweets"),
            ("5 Star", 20.0, "Chocolates & Sweets"),
            ("KitKat", 25.0, "Chocolates & Sweets"),
            ("Munch", 10.0, "Chocolates & Sweets"),
            ("Lollipops", 5.0, "Chocolates & Sweets"),
            # Cleaning Supplies
            ("Phenyl", 90.0, "Cleaning Supplies"),
            ("Detergent Powder", 120.0, "Cleaning Supplies"),
            ("Dishwash Liquid", 110.0, "Cleaning Supplies"),
            ("Floor Cleaner", 150.0, "Cleaning Supplies"),
            ("Toilet Cleaner", 160.0, "Cleaning Supplies"),
            ("Scrub Pads", 25.0, "Cleaning Supplies"),
            ("Mops", 250.0, "Cleaning Supplies"),
            # Personal Care
            ("Soap", 30.0, "Personal Care"),
            ("Shampoo", 180.0, "Personal Care"),
            ("Conditioner", 190.0, "Personal Care"),
            ("Toothpaste", 95.0, "Personal Care"),
            ("Toothbrush", 30.0, "Personal Care"),
            ("Face Wash", 160.0, "Personal Care"),
            ("Hair Oil", 110.0, "Personal Care"),
            ("Talcum Powder", 85.0, "Personal Care"),
            # Vegetables
            ("Potato", 30.0, "Vegetables"),
            ("Tomato", 40.0, "Vegetables"),
            ("Onion", 32.0, "Vegetables"),
            ("Carrot", 60.0, "Vegetables"),
            ("Cabbage", 45.0, "Vegetables"),
            ("Capsicum", 80.0, "Vegetables"),
            ("Ginger", 150.0, "Vegetables"),
            ("Garlic", 170.0, "Vegetables"),
            # Fruits
            ("Apple", 180.0, "Fruits"),
            ("Banana", 50.0, "Fruits"),
            ("Orange", 100.0, "Fruits"),
            ("Grapes", 140.0, "Fruits"),
            ("Papaya", 90.0, "Fruits"),
            # Packaged Food
            ("Maggi", 14.0, "Packaged Food"),
            ("Pasta", 110.0, "Packaged Food"),
            ("Oats", 190.0, "Packaged Food"),
            ("Cornflakes", 210.0, "Packaged Food"),
            ("Jams", 180.0, "Packaged Food"),
            ("Peanut Butter", 280.0, "Packaged Food"),
            # Beverages
            ("Tea", 250.0, "Beverages"),
            ("Coffee", 450.0, "Beverages"),
            ("Green Tea", 320.0, "Beverages"),
            ("Juices", 110.0, "Beverages"),
            ("Soft Drinks", 45.0, "Beverages"),
            ("Energy Drinks", 95.0, "Beverages"),
        ]
        new_count = 0
        for name, price, cat in seed:
            if (name, cat) not in existing:
                coll.insert_one({"name": name, "price": price, "category": cat})
                new_count += 1
        return new_count

    # Bill operations
    def create_bill(self, bill: Dict[str, Any]) -> Dict[str, Any]:
        bill.setdefault("date", datetime.utcnow())
        self.bills.insert_one(bill)
        return {"ok": True}

    def list_bills(self, limit: int = 100) -> List[Dict[str, Any]]:
        return list(self.bills.find().sort("date", -1).limit(limit))

    def get_bill(self, bill_no: str) -> Optional[Dict[str, Any]]:
        return self.bills.find_one({"bill_no": bill_no})

    # Analytics
    def sales_analytics(self) -> Dict[str, Any]:
        now = datetime.utcnow()
        start_today = datetime(now.year, now.month, now.day)
        start_month = datetime(now.year, now.month, 1)
        start_year = datetime(now.year, 1, 1)

        def total_since(start: datetime) -> float:
            cursor = self.bills.find({"date": {"$gte": start}})
            return sum(float(doc.get("grand_total", 0)) for doc in cursor)

        return {
            "today": total_since(start_today),
            "month": total_since(start_month),
            "year": total_since(start_year),
        }


if __name__ == "__main__":  # Simple smoke test
    db = Database.get()
    print("Connected DB collections:", db.db.list_collection_names())
