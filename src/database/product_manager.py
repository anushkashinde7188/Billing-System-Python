from pymongo import MongoClient
from typing import Dict, Optional, List
from datetime import datetime

def connect_to_products_db():
    try:
        client = MongoClient("mongodb://localhost:27017/")
        db = client["RetailBilling"]
        products_collection = db["products"]
        return products_collection
    except Exception as e:
        print(f"Error connecting to MongoDB: {e}")
        return None

def add_product(product_data: Dict) -> bool:
    try:
        collection = connect_to_products_db()
        if collection:
            # Add timestamp for tracking
            product_data["created_at"] = datetime.now()
            product_data["updated_at"] = datetime.now()
            
            # Check if product already exists
            existing = collection.find_one({"code": product_data["code"]})
            if existing:
                return False  # Don't overwrite existing products
            
            collection.insert_one(product_data)
            return True
        return False
    except Exception as e:
        print(f"Error adding product: {e}")
        return False

def get_product_by_code(code: str) -> Optional[Dict]:
    try:
        collection = connect_to_products_db()
        if collection:
            return collection.find_one({"code": code})
        return None
    except Exception as e:
        print(f"Error retrieving product: {e}")
        return None

def get_all_products() -> List[Dict]:
    try:
        collection = connect_to_products_db()
        if collection:
            return list(collection.find({}))
        return []
    except Exception as e:
        print(f"Error retrieving products: {e}")
        return []

def update_product(code: str, updated_data: Dict) -> bool:
    try:
        collection = connect_to_products_db()
        if collection:
            updated_data["updated_at"] = datetime.now()
            result = collection.update_one(
                {"code": code},
                {"$set": updated_data}
            )
            return result.modified_count > 0
        return False
    except Exception as e:
        print(f"Error updating product: {e}")
        return False

def delete_product(code: str) -> bool:
    try:
        collection = connect_to_products_db()
        if collection:
            result = collection.delete_one({"code": code})
            return result.deleted_count > 0
        return False
    except Exception as e:
        print(f"Error deleting product: {e}")
        return False

def update_stock(code: str, quantity_change: int) -> bool:
    """Update product stock. Use positive number to add stock, negative to reduce."""
    try:
        collection = connect_to_products_db()
        if collection:
            result = collection.update_one(
                {"code": code},
                {
                    "$inc": {"stock": quantity_change},
                    "$set": {"updated_at": datetime.now()}
                }
            )
            return result.modified_count > 0
        return False
    except Exception as e:
        print(f"Error updating stock: {e}")
        return False

def get_low_stock_products(threshold: int = 10) -> List[Dict]:
    """Get products with stock below threshold."""
    try:
        collection = connect_to_products_db()
        if collection:
            return list(collection.find({"stock": {"$lte": threshold}}))
        return []
    except Exception as e:
        print(f"Error retrieving low stock products: {e}")
        return []

def get_top_selling_products(limit: int = 10) -> List[Dict]:
    """Get top selling products based on sales count."""
    try:
        collection = connect_to_products_db()
        if collection:
            return list(collection.find().sort("sales_count", -1).limit(limit))
        return []
    except Exception as e:
        print(f"Error retrieving top selling products: {e}")
        return []