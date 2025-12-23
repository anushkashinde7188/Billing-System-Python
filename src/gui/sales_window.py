import tkinter as tk
from tkinter import ttk, messagebox
from sales_analyzer import get_daily_sales, get_monthly_sales, get_top_customers, export_sales_report, get_sales_summary
from datetime import datetime
import calendar

class SalesWindow:
    def __init__(self):
        self.window = tk.Toplevel()
        self.window.title("Sales Analysis")
        self.window.geometry("1000x700")
        self.window.config(bg="#2C2C2C")
        
        # Date Selection Frame
        date_frame = tk.LabelFrame(self.window, text="Select Date Range", font=("Segoe UI", 12, "bold"),
                                 fg="#007ACC", bg="#2C2C2C", bd=2)
        date_frame.pack(fill="x", padx=20, pady=10)
        
        # Year and Month selection
        tk.Label(date_frame, text="Year:", font=("Segoe UI", 10), bg="#2C2C2C", fg="white").pack(side=tk.LEFT, padx=10)
        current_year = datetime.now().year
        self.year_var = tk.StringVar(value=str(current_year))
        self.year_combo = ttk.Combobox(date_frame, textvariable=self.year_var,
                                      values=[str(year) for year in range(current_year-5, current_year+1)],
                                      width=10)
        self.year_combo.pack(side=tk.LEFT, padx=5)
        
        tk.Label(date_frame, text="Month:", font=("Segoe UI", 10), bg="#2C2C2C", fg="white").pack(side=tk.LEFT, padx=10)
        self.month_var = tk.StringVar(value=str(datetime.now().month))
        self.month_combo = ttk.Combobox(date_frame, textvariable=self.month_var,
                                       values=[str(i) for i in range(1, 13)],
                                       width=10)
        self.month_combo.pack(side=tk.LEFT, padx=5)
        
        # Analysis buttons
        tk.Button(date_frame, text="Daily Sales", command=self.show_daily_sales,
                 font=("Segoe UI", 10, "bold"), bg="#007ACC", fg="white").pack(side=tk.LEFT, padx=10)
        tk.Button(date_frame, text="Monthly Sales", command=self.show_monthly_sales,
                 font=("Segoe UI", 10, "bold"), bg="#28A745", fg="white").pack(side=tk.LEFT, padx=10)
        tk.Button(date_frame, text="Top Customers", command=self.show_top_customers,
                 font=("Segoe UI", 10, "bold"), bg="#17A2B8", fg="white").pack(side=tk.LEFT, padx=10)
        
        # Summary Frame
        self.summary_frame = tk.LabelFrame(self.window, text="Sales Summary", font=("Segoe UI", 12, "bold"),
                                         fg="#007ACC", bg="#2C2C2C", bd=2)
        self.summary_frame.pack(fill="x", padx=20, pady=10)
        
        # Summary Labels
        self.summary_labels = {}
        summary_fields = ["Total Sales", "Total Tax", "Total Bills", "Average Bill Value"]
        for i, field in enumerate(summary_fields):
            tk.Label(self.summary_frame, text=f"{field}:", font=("Segoe UI", 10),
                     bg="#2C2C2C", fg="white").grid(row=i//2, column=i%2*2, padx=10, pady=5)
            label = tk.Label(self.summary_frame, text="0", font=("Segoe UI", 10, "bold"),
                            bg="#2C2C2C", fg="#28A745")
            label.grid(row=i//2, column=i%2*2+1, padx=10, pady=5)
            self.summary_labels[field] = label
        
        # Sales List Frame
        list_frame = tk.LabelFrame(self.window, text="Sales List", font=("Segoe UI", 12, "bold"),
                                 fg="#007ACC", bg="#2C2C2C", bd=2)
        list_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Treeview
        columns = ("bill_no", "date", "customer", "items", "total", "tax", "grand_total")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        
        # Configure column headings
        headings = {"bill_no": "Bill No", "date": "Date", "customer": "Customer",
                   "items": "Items", "total": "Total", "tax": "Tax", "grand_total": "Grand Total"}
        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=120)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack tree and scrollbar
        self.tree.pack(side=tk.LEFT, fill="both", expand=True)
        scrollbar.pack(side=tk.RIGHT, fill="y")
        
        # Export Button
        export_frame = tk.Frame(self.window, bg="#2C2C2C")
        export_frame.pack(fill="x", padx=20, pady=10)
        tk.Button(export_frame, text="Export to CSV", command=self.export_data,
                 font=("Segoe UI", 10, "bold"), bg="#DC3545", fg="white").pack(side=tk.RIGHT)
        
        # Initialize with current month's data
        self.show_monthly_sales()
    
    def update_summary(self, summary_data):
        if not summary_data:
            return
        self.summary_labels["Total Sales"].config(text=f"₹{summary_data['total_sales']:.2f}")
        self.summary_labels["Total Tax"].config(text=f"₹{summary_data['total_tax']:.2f}")
        self.summary_labels["Total Bills"].config(text=str(summary_data['total_bills']))
        self.summary_labels["Average Bill Value"].config(text=f"₹{summary_data['average_bill_value']:.2f}")
    
    def clear_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
    
    def show_daily_sales(self):
        try:
            year = int(self.year_var.get())
            month = int(self.month_var.get())
            day = datetime.now().day
            date = datetime(year, month, day)
            
            sales = get_daily_sales(date)
            self.display_sales(sales)
            
            # Update summary
            start_date = datetime(year, month, day)
            end_date = datetime(year, month, day, 23, 59, 59)
            summary = get_sales_summary(start_date, end_date)
            self.update_summary(summary)
            
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid date: {e}")
    
    def show_monthly_sales(self):
        try:
            year = int(self.year_var.get())
            month = int(self.month_var.get())
            
            sales = get_monthly_sales(year, month)
            self.display_sales(sales)
            
            # Update summary
            start_date = datetime(year, month, 1)
            if month == 12:
                end_date = datetime(year + 1, 1, 1)
            else:
                end_date = datetime(year, month + 1, 1)
            summary = get_sales_summary(start_date, end_date)
            self.update_summary(summary)
            
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid date: {e}")
    
    def show_top_customers(self):
        self.clear_tree()
        customers = get_top_customers()
        
        # Reconfigure treeview for customer display
        self.tree["columns"] = ("phone", "name", "total_purchases", "visit_count")
        for col in self.tree["columns"]:
            self.tree.heading(col, text=col.replace("_", " ").title())
        
        for customer in customers:
            self.tree.insert("", tk.END, values=(
                customer["_id"],
                customer["customer_name"],
                f"₹{customer['total_purchases']:.2f}",
                customer["visit_count"]
            ))
    
    def display_sales(self, sales):
        self.clear_tree()
        
        # Reconfigure treeview for sales display
        self.tree["columns"] = ("bill_no", "date", "customer", "items", "total", "tax", "grand_total")
        for col in self.tree["columns"]:
            self.tree.heading(col, text=col.replace("_", " ").title())
        
        for sale in sales:
            self.tree.insert("", tk.END, values=(
                sale["bill_no"],
                sale["date"],
                sale["customer_name"],
                len(sale["items"]),
                f"₹{sale['total']:.2f}",
                f"₹{sale['tax']:.2f}",
                f"₹{sale['grand_total']:.2f}"
            ))
    
    def export_data(self):
        try:
            year = int(self.year_var.get())
            month = int(self.month_var.get())
            month_name = calendar.month_name[month]
            
            # Get the data
            sales = get_monthly_sales(year, month)
            
            if not sales:
                messagebox.showinfo("No Data", "No sales data to export")
                return
            
            # Export to CSV
            filename = f"sales_report_{year}_{month_name}.csv"
            if export_sales_report(sales, filename):
                messagebox.showinfo("Success", f"Report exported successfully as {filename}")
            else:
                messagebox.showerror("Error", "Failed to export report")
                
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid date: {e}")