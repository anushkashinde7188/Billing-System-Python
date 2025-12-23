import tkinter as tk
from tkinter import ttk, messagebox
from product_manager import add_product, get_product_by_code, get_all_products, update_product, delete_product, update_stock

class ProductWindow:
    def __init__(self):
        self.window = tk.Toplevel()
        self.window.title("Product Management")
        self.window.geometry("900x600")
        self.window.config(bg="#2C2C2C")
        
        # Product Details Frame
        details_frame = tk.LabelFrame(self.window, text="Product Details", font=("Segoe UI", 12, "bold"),
                                    fg="#007ACC", bg="#2C2C2C", bd=2)
        details_frame.pack(fill="x", padx=20, pady=10)
        
        # Product Fields
        fields = [("Code:", "code"), ("Name:", "name"), ("Price:", "price"),
                 ("Stock:", "stock"), ("Category:", "category")]
        self.entries = {}
        
        for i, (label, key) in enumerate(fields):
            tk.Label(details_frame, text=label, font=("Segoe UI", 10), bg="#2C2C2C", fg="white").grid(row=i, column=0, padx=10, pady=5)
            entry = tk.Entry(details_frame, font=("Segoe UI", 10), bg="#3C3C3C", fg="white", width=40)
            entry.grid(row=i, column=1, padx=10, pady=5)
            self.entries[key] = entry
        
        # Buttons Frame
        btn_frame = tk.Frame(self.window, bg="#2C2C2C")
        btn_frame.pack(pady=10)
        
        buttons = [
            ("Add Product", self.add_product, "#28A745"),
            ("Update Product", self.update_product, "#007ACC"),
            ("Delete Product", self.delete_product, "#DC3545"),
            ("Search Product", self.search_product, "#17A2B8")
        ]
        
        for text, command, color in buttons:
            tk.Button(btn_frame, text=text, command=command, font=("Segoe UI", 10, "bold"),
                     bg=color, fg="white", width=15).pack(side=tk.LEFT, padx=5)
        
        # Stock Management Frame
        stock_frame = tk.LabelFrame(self.window, text="Stock Management", font=("Segoe UI", 12, "bold"),
                                  fg="#007ACC", bg="#2C2C2C", bd=2)
        stock_frame.pack(fill="x", padx=20, pady=10)
        
        # Stock adjustment fields
        tk.Label(stock_frame, text="Quantity:", font=("Segoe UI", 10), bg="#2C2C2C", fg="white").pack(side=tk.LEFT, padx=10)
        self.stock_qty = tk.Entry(stock_frame, font=("Segoe UI", 10), bg="#3C3C3C", fg="white", width=10)
        self.stock_qty.pack(side=tk.LEFT, padx=5)
        
        tk.Button(stock_frame, text="Add Stock", command=lambda: self.adjust_stock(1),
                  font=("Segoe UI", 10, "bold"), bg="#28A745", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(stock_frame, text="Remove Stock", command=lambda: self.adjust_stock(-1),
                  font=("Segoe UI", 10, "bold"), bg="#DC3545", fg="white").pack(side=tk.LEFT, padx=5)
        
        # Product List Frame
        list_frame = tk.LabelFrame(self.window, text="Product List", font=("Segoe UI", 12, "bold"),
                                 fg="#007ACC", bg="#2C2C2C", bd=2)
        list_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Treeview
        columns = ("code", "name", "price", "stock", "category")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=10)
        
        # Configure column headings
        for col in columns:
            self.tree.heading(col, text=col.title())
            self.tree.column(col, width=150)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack tree and scrollbar
        self.tree.pack(side=tk.LEFT, fill="both", expand=True)
        scrollbar.pack(side=tk.RIGHT, fill="y")
        
        # Bind tree selection
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        
        # Load initial data
        self.load_products()
    
    def clear_entries(self):
        for entry in self.entries.values():
            entry.delete(0, tk.END)
        self.stock_qty.delete(0, tk.END)
    
    def get_entry_data(self):
        data = {key: entry.get().strip() for key, entry in self.entries.items()}
        if 'price' in data:
            try:
                data['price'] = float(data['price'])
            except ValueError:
                data['price'] = 0.0
        if 'stock' in data:
            try:
                data['stock'] = int(data['stock'])
            except ValueError:
                data['stock'] = 0
        return data
    
    def load_products(self):
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Load products from database
        products = get_all_products()
        for product in products:
            self.tree.insert("", tk.END, values=(product["code"], product["name"],
                                               product["price"], product["stock"],
                                               product.get("category", "")))
    
    def add_product(self):
        data = self.get_entry_data()
        if not data["code"] or not data["name"] or not data["price"]:
            messagebox.showerror("Error", "Code, Name and Price are required fields")
            return
        
        if add_product(data):
            messagebox.showinfo("Success", "Product added successfully")
            self.clear_entries()
            self.load_products()
        else:
            messagebox.showerror("Error", "Failed to add product")
    
    def update_product(self):
        data = self.get_entry_data()
        if not data["code"]:
            messagebox.showerror("Error", "Product code is required for updating")
            return
        
        if update_product(data["code"], data):
            messagebox.showinfo("Success", "Product updated successfully")
            self.clear_entries()
            self.load_products()
        else:
            messagebox.showerror("Error", "Failed to update product")
    
    def delete_product(self):
        data = self.get_entry_data()
        if not data["code"]:
            messagebox.showerror("Error", "Product code is required for deletion")
            return
        
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this product?"):
            if delete_product(data["code"]):
                messagebox.showinfo("Success", "Product deleted successfully")
                self.clear_entries()
                self.load_products()
            else:
                messagebox.showerror("Error", "Failed to delete product")
    
    def search_product(self):
        code = self.entries["code"].get().strip()
        if not code:
            messagebox.showerror("Error", "Please enter a product code to search")
            return
        
        product = get_product_by_code(code)
        if product:
            self.clear_entries()
            for key, entry in self.entries.items():
                if key in product:
                    entry.insert(0, str(product[key]))
        else:
            messagebox.showinfo("Not Found", "No product found with this code")
    
    def adjust_stock(self, multiplier):
        code = self.entries["code"].get().strip()
        try:
            quantity = int(self.stock_qty.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid quantity")
            return
        
        if not code:
            messagebox.showerror("Error", "Please select a product first")
            return
        
        if update_stock(code, quantity * multiplier):
            messagebox.showinfo("Success", "Stock updated successfully")
            self.load_products()
            self.search_product()  # Refresh the current product details
        else:
            messagebox.showerror("Error", "Failed to update stock")
    
    def on_select(self, event):
        selected_items = self.tree.selection()
        if not selected_items:
            return
        
        # Get values of selected item
        values = self.tree.item(selected_items[0])["values"]
        
        # Clear and populate entries
        self.clear_entries()
        for (key, entry), value in zip(self.entries.items(), values):
            entry.insert(0, str(value))