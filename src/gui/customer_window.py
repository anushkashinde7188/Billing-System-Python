import tkinter as tk
from tkinter import ttk, messagebox
from customer_manager import add_customer, get_customer_by_phone, get_all_customers, update_customer, delete_customer

class CustomerWindow:
    def __init__(self):
        self.window = tk.Toplevel()
        self.window.title("Customer Management")
        self.window.geometry("800x600")
        self.window.config(bg="#2C2C2C")
        
        # Customer Details Frame
        details_frame = tk.LabelFrame(self.window, text="Customer Details", font=("Segoe UI", 12, "bold"),
                                    fg="#007ACC", bg="#2C2C2C", bd=2)
        details_frame.pack(fill="x", padx=20, pady=10)
        
        # Customer Fields
        fields = [("Name:", "name"), ("Phone:", "phone"), ("Email:", "email"), ("Address:", "address")]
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
            ("Add Customer", self.add_customer, "#28A745"),
            ("Update Customer", self.update_customer, "#007ACC"),
            ("Delete Customer", self.delete_customer, "#DC3545"),
            ("Search Customer", self.search_customer, "#17A2B8")
        ]
        
        for text, command, color in buttons:
            tk.Button(btn_frame, text=text, command=command, font=("Segoe UI", 10, "bold"),
                     bg=color, fg="white", width=15).pack(side=tk.LEFT, padx=5)
        
        # Customer List Frame
        list_frame = tk.LabelFrame(self.window, text="Customer List", font=("Segoe UI", 12, "bold"),
                                 fg="#007ACC", bg="#2C2C2C", bd=2)
        list_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Treeview
        columns = ("name", "phone", "email", "address")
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
        self.load_customers()
    
    def clear_entries(self):
        for entry in self.entries.values():
            entry.delete(0, tk.END)
    
    def get_entry_data(self):
        return {key: entry.get().strip() for key, entry in self.entries.items()}
    
    def load_customers(self):
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Load customers from database
        customers = get_all_customers()
        for customer in customers:
            self.tree.insert("", tk.END, values=(customer["name"], customer["phone"],
                                               customer.get("email", ""), customer.get("address", "")))
    
    def add_customer(self):
        data = self.get_entry_data()
        if not data["name"] or not data["phone"]:
            messagebox.showerror("Error", "Name and Phone are required fields")
            return
        
        if add_customer(data):
            messagebox.showinfo("Success", "Customer added successfully")
            self.clear_entries()
            self.load_customers()
        else:
            messagebox.showerror("Error", "Failed to add customer")
    
    def update_customer(self):
        data = self.get_entry_data()
        if not data["phone"]:
            messagebox.showerror("Error", "Phone number is required for updating")
            return
        
        if update_customer(data["phone"], data):
            messagebox.showinfo("Success", "Customer updated successfully")
            self.clear_entries()
            self.load_customers()
        else:
            messagebox.showerror("Error", "Failed to update customer")
    
    def delete_customer(self):
        data = self.get_entry_data()
        if not data["phone"]:
            messagebox.showerror("Error", "Phone number is required for deletion")
            return
        
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this customer?"):
            if delete_customer(data["phone"]):
                messagebox.showinfo("Success", "Customer deleted successfully")
                self.clear_entries()
                self.load_customers()
            else:
                messagebox.showerror("Error", "Failed to delete customer")
    
    def search_customer(self):
        phone = self.entries["phone"].get().strip()
        if not phone:
            messagebox.showerror("Error", "Please enter a phone number to search")
            return
        
        customer = get_customer_by_phone(phone)
        if customer:
            self.clear_entries()
            for key, entry in self.entries.items():
                if key in customer:
                    entry.insert(0, customer[key])
        else:
            messagebox.showinfo("Not Found", "No customer found with this phone number")
    
    def on_select(self, event):
        selected_items = self.tree.selection()
        if not selected_items:
            return
        
        # Get values of selected item
        values = self.tree.item(selected_items[0])["values"]
        
        # Clear and populate entries
        self.clear_entries()
        for (key, entry), value in zip(self.entries.items(), values):
            entry.insert(0, value)