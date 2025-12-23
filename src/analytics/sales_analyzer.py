from pymongo import MongoClient
from typing import Dict, List
from datetime import datetime, timedelta
import csv
import os

def connect_to_db():
    try:
        client = MongoClient("mongodb://localhost:27017/")
        db = client["RetailBilling"]
        return db
    except Exception as e:
        print(f"Error connecting to MongoDB: {e}")
        return None

def get_daily_sales(date: datetime) -> List[Dict]:
    try:
        db = connect_to_db()
        if db:
            start_date = date.replace(hour=0, minute=0, second=0, microsecond=0)
            end_date = start_date + timedelta(days=1)
            return list(db.bills.find({
                "date": {
                    "$gte": start_date.strftime('%Y-%m-%d %H:%M:%S'),
                    "$lt": end_date.strftime('%Y-%m-%d %H:%M:%S')
                }
            }))
    except Exception as e:
        print(f"Error getting daily sales: {e}")
        return []

def get_monthly_sales(year: int, month: int) -> List[Dict]:
    try:
        db = connect_to_db()
        if db:
            start_date = datetime(year, month, 1)
            if month == 12:
                end_date = datetime(year + 1, 1, 1)
            else:
                end_date = datetime(year, month + 1, 1)
            return list(db.bills.find({
                "date": {
                    "$gte": start_date.strftime('%Y-%m-%d %H:%M:%S'),
                    "$lt": end_date.strftime('%Y-%m-%d %H:%M:%S')
                }
            }))
    except Exception as e:
        print(f"Error getting monthly sales: {e}")
        return []

def get_top_customers(limit: int = 10) -> List[Dict]:
    try:
        db = connect_to_db()
        if db:
            pipeline = [
                {"$group": {
                    "_id": "$phone",
                    "total_purchases": {"$sum": "$grand_total"},
                    "visit_count": {"$sum": 1},
                    "customer_name": {"$first": "$customer_name"}
                }},
                {"$sort": {"total_purchases": -1}},
                {"$limit": limit}
            ]
            return list(db.bills.aggregate(pipeline))
    except Exception as e:
        print(f"Error getting top customers: {e}")
        return []

def export_sales_report(sales_data: List[Dict], filename: str) -> bool:
    try:
        if not sales_data:
            return False
            
        # Ensure the reports directory exists
        os.makedirs('reports', exist_ok=True)
        filepath = os.path.join('reports', filename)
        
        # Get all unique fields from the sales data
        fields = set()
        for sale in sales_data:
            fields.update(sale.keys())
        fields = list(fields)
        
        with open(filepath, 'w', newline='') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fields)
            writer.writeheader()
            for sale in sales_data:
                writer.writerow(sale)
        return True
    except Exception as e:
        print(f"Error exporting sales report: {e}")
        return False

def get_sales_summary(start_date: datetime, end_date: datetime) -> Dict:
    try:
        db = connect_to_db()
        if db:
            pipeline = [
                {"$match": {
                    "date": {
                        "$gte": start_date.strftime('%Y-%m-%d %H:%M:%S'),
                        "$lt": end_date.strftime('%Y-%m-%d %H:%M:%S')
                    }
                }},
                {"$group": {
                    "_id": None,
                    "total_sales": {"$sum": "$grand_total"},
                    "total_tax": {"$sum": "$tax"},
                    "total_bills": {"$sum": 1},
                    "average_bill_value": {"$avg": "$grand_total"}
                }}
            ]
            result = list(db.bills.aggregate(pipeline))
            return result[0] if result else {}
    except Exception as e:
        print(f"Error getting sales summary: {e}")
        return {}