import tkinter as tk
from tkinter import ttk, messagebox
from ..database.db_handler import connect_to_db, save_bill, get_bill_by_number
from ..pdf.pdf_generator import create_bill_pdf
import random
import datetime
from .email_window import EmailWindow

# Price of items
prices = {
    "Bath Soap": 40, "Face Cream": 120, "Face Wash": 60, "Hair Spray": 180,
    "Hair Gel": 140, "Body Lotion": 180, "Rice": 80, "Oil": 150,
    "Daal": 70, "Wheat": 60, "Sugar": 45, "Tea": 150,
    "Maaza": 40, "Pepsi": 35, "Sprite": 35, "Dew": 35,
    "Frooti": 40, "Coca cola": 35
}

class BillingSystem:
    def __init__(self, root, bills_collection):
        self.root = root
        self.bills_collection = bills_collection
        self.items_purchased = []
        self.total_price = 0
        self.total_tax = 0
        
        # Initialize GUI components
        self.setup_gui()
        
    def setup_gui(self):
        # Add window close handler
        def on_closing():
            if messagebox.askokcancel("Quit", "Do you want to quit?"):
                self.root.quit()

        self.root.protocol("WM_DELETE_WINDOW", on_closing)
        self.root.config(bg="#1E1E1E")

        # Set custom styles
        style = ttk.Style()
        style.configure('Custom.TEntry', fieldbackground='#2C2C2C', foreground='white')
        style.configure('Custom.TButton', background='#007ACC', foreground='white')
        style.configure('Custom.TFrame', background='#1E1E1E')
        style.configure('Custom.TLabel', background='#1E1E1E', foreground='white')

        # Title frame with modern design
        title_frame = tk.Frame(self.root, bg="#007ACC", height=60)
        title_frame.pack(side=tk.TOP, fill=tk.X)
        title_frame.pack_propagate(False)

        title = tk.Label(title_frame, text="MyBill Book", font=("Segoe UI", 25, "bold"), bg="#007ACC", fg="white")
        title.pack(side=tk.LEFT, padx=20)

        # Add subtitle
        subtitle = tk.Label(title_frame, text="Retail Billing System", font=("Segoe UI", 14), bg="#007ACC", fg="#E0E0E0")
        subtitle.pack(side=tk.LEFT, padx=10)

        # ---------- Customer Details Frame ----------
        self.customer_frame = tk.LabelFrame(self.root, text="Customer Details", font=("Segoe UI", 12, "bold"), fg="#007ACC", bg="#2C2C2C", bd=2, relief=tk.GROOVE)
        self.customer_frame.place(x=0, y=60, relwidth=1, height=80)

        tk.Label(self.customer_frame, text="Name", font=("Segoe UI", 12), bg="#2C2C2C", fg="#E0E0E0").grid(row=0, column=0, padx=20)
        # Create StringVar for validation
        self.name_var = tk.StringVar()
        self.phone_var = tk.StringVar()
        self.bill_no_var = tk.StringVar()

        self.entry_name = tk.Entry(self.customer_frame, width=20, font=("Segoe UI", 12), bg="white", fg="black", relief=tk.FLAT, textvariable=self.name_var)
        self.entry_name.grid(row=0, column=1, padx=10)
        self.entry_name.insert(0, "Enter customer name")
        self.entry_name.config(fg='gray')

        tk.Label(self.customer_frame, text="Phone Number", font=("Arial", 12, "bold"), bg="black", fg="white").grid(row=0, column=2, padx=20)
        self.entry_phone = tk.Entry(self.customer_frame, width=20, font=("Arial", 12), bg="white", relief=tk.SUNKEN, textvariable=self.phone_var)
        self.entry_phone.grid(row=0, column=3, padx=10)
        self.entry_phone.insert(0, "Enter phone number")
        self.entry_phone.config(fg='gray')

        tk.Label(self.customer_frame, text="Bill Number", font=("Arial", 12, "bold"), bg="black", fg="white").grid(row=0, column=4, padx=20)
        self.entry_bill_no = tk.Entry(self.customer_frame, width=15, font=("Arial", 12), bg="white", relief=tk.SUNKEN, textvariable=self.bill_no_var)
        self.entry_bill_no.grid(row=0, column=5, padx=10)

        # Generate random bill number when app starts
        bill_number = str(random.randint(1000, 9999))
        self.entry_bill_no.delete(0, tk.END)
        self.entry_bill_no.insert(0, bill_number)
        print("Bill number generated:", bill_number)

        # Add validation functions
        def on_entry_click(event, placeholder):
            widget = event.widget
            if widget.get() == placeholder:
                widget.delete(0, tk.END)
                widget.config(fg='black')

        def on_focus_out(event, placeholder):
            widget = event.widget
            if not widget.get():
                widget.insert(0, placeholder)
                widget.config(fg='gray')

        def validate_phone(P):
            if P == "" or (P.isdigit() and len(P) <= 10):
                return True
            return False

        phone_validation = self.root.register(validate_phone)
        self.entry_phone.config(validate="key", validatecommand=(phone_validation, '%P'))

        # Bind events
        self.entry_name.bind('<FocusIn>', lambda e: on_entry_click(e, "Enter customer name"))
        self.entry_name.bind('<FocusOut>', lambda e: on_focus_out(e, "Enter customer name"))
        self.entry_phone.bind('<FocusIn>', lambda e: on_entry_click(e, "Enter phone number"))
        self.entry_phone.bind('<FocusOut>', lambda e: on_focus_out(e, "Enter phone number"))

        # Add search button
        btn_search = tk.Button(self.customer_frame, text="SEARCH", width=10, font=("Segoe UI", 12, "bold"), bg="#007ACC", fg="white", relief=tk.FLAT, cursor="hand2", command=self.search_bill)
        btn_search.grid(row=0, column=6, padx=10)

        # ---------- Categories ----------
        # Cosmetics
        cosmetics_frame = tk.LabelFrame(self.root, text="Cosmetics", font=("Segoe UI", 12, "bold"), fg="#FFD700", bg="#2C2C2C", bd=2, relief=tk.GROOVE)
        cosmetics_frame.place(x=10, y=150, width=320, height=380)

        cosmetics = ["Bath Soap", "Face Cream", "Face Wash", "Hair Spray", "Hair Gel", "Body Lotion"]
        self.cosmetic_vars = {}

        for i, item in enumerate(cosmetics):
            # Item label
            tk.Label(cosmetics_frame, text=item, font=("Segoe UI", 11), bg="#2C2C2C", fg="white").place(x=20, y=20 + i*50)
            
            # Entry box
            var = tk.StringVar(value="0")
            entry = tk.Entry(cosmetics_frame, textvariable=var, width=15, font=("Segoe UI", 11),
                            bg="white", fg="black", relief=tk.SUNKEN, justify="left")
            entry.place(x=160, y=20 + i*50)
            entry.config(validate="key", validatecommand=(self.root.register(lambda P: P.isdigit() or P == ""), "%P"))
            self.cosmetic_vars[item] = var

        # Grocery
        grocery_frame = tk.LabelFrame(self.root, text="Grocery", font=("Segoe UI", 12, "bold"), fg="#FFD700", bg="#2C2C2C", bd=2, relief=tk.GROOVE)
        grocery_frame.place(x=340, y=150, width=320, height=380)

        grocery = ["Rice", "Oil", "Daal", "Wheat", "Sugar", "Tea"]
        self.grocery_vars = {}

        for i, item in enumerate(grocery):
            # Item label
            tk.Label(grocery_frame, text=item, font=("Segoe UI", 11), bg="#2C2C2C", fg="white").place(x=20, y=20 + i*50)
            
            # Entry box
            var = tk.StringVar(value="0")
            entry = tk.Entry(grocery_frame, textvariable=var, width=15, font=("Segoe UI", 11),
                            bg="white", fg="black", relief=tk.SUNKEN, justify="left")
            entry.place(x=160, y=20 + i*50)
            entry.config(validate="key", validatecommand=(self.root.register(lambda P: P.isdigit() or P == ""), "%P"))
            self.grocery_vars[item] = var

        # Cold Drinks
        drinks_frame = tk.LabelFrame(self.root, text="Cold Drinks", font=("Segoe UI", 12, "bold"), fg="#FFD700", bg="#2C2C2C", bd=2, relief=tk.GROOVE)
        drinks_frame.place(x=670, y=150, width=320, height=380)

        drinks = ["Maaza", "Pepsi", "Sprite", "Dew", "Frooti", "Coca cola"]
        self.drink_vars = {}

        for i, item in enumerate(drinks):
            # Item label
            tk.Label(drinks_frame, text=item, font=("Segoe UI", 11), bg="#2C2C2C", fg="white").place(x=20, y=20 + i*50)
            
            # Entry box
            var = tk.StringVar(value="0")
            entry = tk.Entry(drinks_frame, textvariable=var, width=15, font=("Segoe UI", 11),
                            bg="white", fg="black", relief=tk.SUNKEN, justify="left")
            entry.place(x=160, y=20 + i*50)
            entry.config(validate="key", validatecommand=(self.root.register(lambda P: P.isdigit() or P == ""), "%P"))
            self.drink_vars[item] = var

        # ---------- Bill Area ----------
        bill_frame = tk.LabelFrame(self.root, text="Bill Area", font=("Segoe UI", 12, "bold"), fg="#007ACC", bg="#2C2C2C", bd=2, relief=tk.GROOVE)
        bill_frame.place(x=1000, y=150, width=270, height=380)

        bill_title = tk.Label(bill_frame, text="Bill Preview", font=("Segoe UI", 15, "bold"), bg="#3C3C3C", fg="white")
        bill_title.pack(fill=tk.X)

        scroll_y = tk.Scrollbar(bill_frame, orient=tk.VERTICAL)
        self.text_area = tk.Text(bill_frame, yscrollcommand=scroll_y.set, font=("Consolas", 10), bg="#2C2C2C", fg="white", relief=tk.FLAT)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_y.config(command=self.text_area.yview)
        self.text_area.pack(fill=tk.BOTH, expand=1)

        # ---------- Bill Menu ----------
        bill_menu_frame = tk.LabelFrame(self.root, text="Bill Summary", font=("Segoe UI", 12, "bold"), fg="#007ACC", bg="#2C2C2C", bd=2, relief=tk.GROOVE)
        bill_menu_frame.place(x=10, y=600, relwidth=0.98, height=180)

        # Dictionary to store category entries
        self.category_entries = {}

        # Add price and tax fields with modern styling
        for i, category in enumerate(["Cosmetic", "Grocery", "Cold Drink"]):
            category_frame = tk.Frame(bill_menu_frame, bg="#2C2C2C")
            category_frame.grid(row=0, column=i, padx=20, pady=10)
            
            tk.Label(category_frame, text=category, font=("Segoe UI", 11, "bold"), bg="#2C2C2C", fg="#007ACC").pack(anchor="w")
            
            price_frame = tk.Frame(category_frame, bg="#2C2C2C")
            price_frame.pack(fill="x", pady=5)
            tk.Label(price_frame, text="Price:", font=("Segoe UI", 10), bg="#2C2C2C", fg="#E0E0E0").pack(side="left")
            price_entry = tk.Entry(price_frame, width=12, font=("Segoe UI", 10), bg="#3C3C3C", fg="white", relief=tk.FLAT)
            price_entry.pack(side="right")
            price_entry.insert(0, "0.00")
            
            tax_frame = tk.Frame(category_frame, bg="#2C2C2C")
            tax_frame.pack(fill="x", pady=5)
            tk.Label(tax_frame, text="Tax:", font=("Segoe UI", 10), bg="#2C2C2C", fg="#E0E0E0").pack(side="left")
            tax_entry = tk.Entry(tax_frame, width=12, font=("Segoe UI", 10), bg="#3C3C3C", fg="white", relief=tk.FLAT)
            tax_entry.pack(side="right")
            tax_entry.insert(0, "0.00")
            
            # Store entries for later access
            self.category_entries[category.lower().replace(" ", "_")] = {
                "price": price_entry,
                "tax": tax_entry
            }

        # Button frame
        button_frame = tk.Frame(bill_menu_frame, bg="#2C2C2C")
        button_frame.grid(row=0, column=3, padx=20, pady=10)

        # Modern styled buttons
        btn_total = tk.Button(button_frame, text="Calculate Total", font=("Segoe UI", 11, "bold"), bg="#007ACC", fg="white", 
                            width=12, relief=tk.FLAT, cursor="hand2", activebackground="#005999", command=self.calculate_total)
        btn_total.pack(pady=8)

        btn_generate = tk.Button(button_frame, text="Generate Bill", font=("Segoe UI", 11, "bold"), bg="#007ACC", fg="white", 
                                width=12, relief=tk.FLAT, cursor="hand2", activebackground="#005999", command=self.generate_bill)
        btn_generate.pack(pady=8)

        # Action buttons frame
        action_frame = tk.Frame(bill_menu_frame, bg="#2C2C2C")
        action_frame.grid(row=0, column=4, padx=20, pady=10)

        btn_email = tk.Button(action_frame, text="Send Email", font=("Segoe UI", 11, "bold"), bg="#28A745", fg="white",
                            width=12, relief=tk.FLAT, cursor="hand2", activebackground="#218838", command=self.send_bill_email)
        btn_email.pack(pady=8)

        btn_print = tk.Button(action_frame, text="Print Bill", font=("Segoe UI", 11, "bold"), bg="#17A2B8", fg="white",
                            width=12, relief=tk.FLAT, cursor="hand2", activebackground="#138496", command=self.print_bill)
        btn_print.pack(pady=8)

        btn_clear = tk.Button(action_frame, text="Clear All", font=("Segoe UI", 11, "bold"), bg="#DC3545", fg="white",
                            width=12, relief=tk.FLAT, cursor="hand2", activebackground="#C82333", command=self.clear_all)
        btn_clear.pack(pady=8)

    def send_bill_email(self):
        if not self.text_area.get("1.0", tk.END).strip():
            messagebox.showerror("Error", "Please generate a bill first")
            return
        EmailWindow(self.text_area.get("1.0", tk.END))

    def clear_all(self):
        # Clear customer details
        self.entry_name.delete(0, tk.END)
        self.entry_name.insert(0, "Enter customer name")
        self.entry_name.config(fg='gray')
        self.entry_phone.delete(0, tk.END)
        self.entry_phone.insert(0, "Enter phone number")
        self.entry_phone.config(fg='gray')
        
        # Generate new bill number
        bill_number = str(random.randint(1000, 9999))
        self.entry_bill_no.delete(0, tk.END)
        self.entry_bill_no.insert(0, bill_number)
        
        # Clear all product quantities
        for var in self.cosmetic_vars.values():
            var.set("0")
        for var in self.grocery_vars.values():
            var.set("0")
        for var in self.drink_vars.values():
            var.set("0")
        
        # Clear bill menu entries
        for category in self.category_entries.values():
            category['price'].delete(0, tk.END)
            category['price'].insert(0, "0.00")
            category['tax'].delete(0, tk.END)
            category['tax'].insert(0, "0.00")
        
        # Clear bill area
        self.text_area.delete(1.0, tk.END)

    def calculate_total(self):
        self.total_price = 0
        self.total_tax = 0
        self.items_purchased = []
        
        # Initialize category totals and tax rates
        category_totals = {
            'cosmetic': {'total': 0, 'tax_rate': 0.05},
            'grocery': {'total': 0, 'tax_rate': 0.05},
            'cold_drink': {'total': 0, 'tax_rate': 0.05}
        }

        # Calculate category totals with validation
        def process_category(items_dict, category_key):
            for name, var in items_dict.items():
                try:
                    qty = int(var.get() or 0)
                    if qty < 0:
                        messagebox.showerror("Error", f"Invalid quantity for {name}")
                        return False
                    if qty > 0:
                        price = prices.get(name, 0)
                        total = qty * price
                        self.items_purchased.append({"product": name, "qty": qty, "price": total})
                        category_totals[category_key]['total'] += total
                except ValueError:
                    messagebox.showerror("Error", f"Invalid quantity for {name}")
                    return False
            return True

        # Process each category
        if not all([
            process_category(self.cosmetic_vars, 'cosmetic'),
            process_category(self.grocery_vars, 'grocery'),
            process_category(self.drink_vars, 'cold_drink')
        ]):
            return

        # Update bill menu entries with category-wise analysis
        for category, data in category_totals.items():
            if category in self.category_entries:
                subtotal = data['total']
                tax = round(subtotal * data['tax_rate'], 2)
                
                # Update price field
                self.category_entries[category]['price'].delete(0, tk.END)
                self.category_entries[category]['price'].insert(0, f"{subtotal:.2f}")
                
                # Update tax field
                self.category_entries[category]['tax'].delete(0, tk.END)
                self.category_entries[category]['tax'].insert(0, f"{tax:.2f}")
                
                # Accumulate totals
                self.total_price += subtotal
                self.total_tax += tax

        if self.total_price > 0:
            messagebox.showinfo("Total Calculated", 
                f"Subtotal: ₹{self.total_price:.2f}\n" 
                f"Tax: ₹{self.total_tax:.2f}\n"
                f"Grand Total: ₹{(self.total_price + self.total_tax):.2f}")
        else:
            messagebox.showwarning("No Items", "Please add items to calculate total")

    def generate_bill(self):
        if not self.entry_name.get() or not self.entry_phone.get():
            messagebox.showerror("Input Error", "Customer details are required.")
            return
        if not self.items_purchased:
            messagebox.showerror("No Items", "Please add at least one item.")
            return

        bill_no = self.entry_bill_no.get()
        self.text_area.delete("1.0", tk.END)
        self.text_area.insert(tk.END, f"\tWelcome to Retail Store\n")
        self.text_area.insert(tk.END, f"Bill No: {bill_no}\n")
        self.text_area.insert(tk.END, f"Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        self.text_area.insert(tk.END, f"Name: {self.entry_name.get()}\n")
        self.text_area.insert(tk.END, f"Phone: {self.entry_phone.get()}\n\n")
        self.text_area.insert(tk.END, f"Item\t\tQty\tPrice\n")
        self.text_area.insert(tk.END, "-"*40 + "\n")
        for item in self.items_purchased:
            self.text_area.insert(tk.END, f"{item['product']}\t\t{item['qty']}\t{item['price']}\n")
        self.text_area.insert(tk.END, "-"*40 + "\n")
        self.text_area.insert(tk.END, f"Total Price: ₹{self.total_price}\n")
        self.text_area.insert(tk.END, f"Tax (5%): ₹{self.total_tax}\n")
        self.text_area.insert(tk.END, f"Grand Total: ₹{self.total_price + self.total_tax}\n")
        
        # Save the bill to MongoDB
        bill_data = {
            "bill_no": bill_no,
            "customer_name": self.entry_name.get(),
            "phone": self.entry_phone.get(),
            "items": self.items_purchased,
            "total": self.total_price,
            "tax": self.total_tax,
            "grand_total": self.total_price + self.total_tax,
            "date": datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        try:
            if save_bill(bill_data):
                messagebox.showinfo("Bill Generated", f"Bill {bill_no} generated successfully!")
            else:
                messagebox.showerror("Error", "Failed to save bill to database")
        except Exception as e:
            messagebox.showerror("Error", f"Error saving bill: {str(e)}")

    def search_bill(self):
        bill_no = self.entry_bill_no.get()
        if not bill_no:
            messagebox.showerror("Error", "Please enter a bill number")
            return
        
        try:
            bill_data = get_bill_by_number(bill_no)
            if bill_data:
                # Clear the form
                self.entry_name.delete(0, tk.END)
                self.entry_phone.delete(0, tk.END)
                
                # Fill in customer details
                self.entry_name.insert(0, bill_data['customer_name'])
                self.entry_phone.insert(0, bill_data['phone'])
                
                # Clear and fill the bill area
                self.text_area.delete("1.0", tk.END)
                self.text_area.insert(tk.END, f"\tWelcome to Retail Store\n")
                self.text_area.insert(tk.END, f"Bill No: {bill_data['bill_no']}\n")
                self.text_area.insert(tk.END, f"Date: {bill_data['date']}\n")
                self.text_area.insert(tk.END, f"Name: {bill_data['customer_name']}\n")
                self.text_area.insert(tk.END, f"Phone: {bill_data['phone']}\n\n")
                self.text_area.insert(tk.END, f"Item\t\tQty\tPrice\n")
                self.text_area.insert(tk.END, "-"*40 + "\n")
                
                # Fill in items
                for item in bill_data['items']:
                    self.text_area.insert(tk.END, f"{item['product']}\t\t{item['qty']}\t{item['price']}\n")
                
                self.text_area.insert(tk.END, "-"*40 + "\n")
                self.text_area.insert(tk.END, f"Total Price: ₹{bill_data['total']}\n")
                self.text_area.insert(tk.END, f"Tax (5%): ₹{bill_data['tax']}\n")
                self.text_area.insert(tk.END, f"Grand Total: ₹{bill_data['grand_total']}\n")
                
                # Update the category totals
                for category in self.category_entries.values():
                    category['price'].delete(0, tk.END)
                    category['price'].insert(0, "0.00")
                    category['tax'].delete(0, tk.END)
                    category['tax'].insert(0, "0.00")
            else:
                messagebox.showerror("Error", f"Bill {bill_no} not found")
        except Exception as e:
            messagebox.showerror("Error", f"Error retrieving bill: {str(e)}")

    def print_bill(self):
        try:
            # Get current bill data
            bill_data = {
                "bill_no": self.entry_bill_no.get(),
                "date": datetime.datetime.now().strftime("%Y-%m-%d"),
                "customer_name": self.entry_name.get(),
                "phone": self.entry_phone.get(),
                "items": [],
                "total": self.total_price,
                "tax": self.total_tax,
                "grand_total": self.total_price + self.total_tax
            }
            
            # Add items to bill data
            for category in [self.cosmetic_vars, self.grocery_vars, self.drink_vars]:
                for item, var in category.items():
                    quantity = var.get()
                    if quantity and int(quantity) > 0:
                        bill_data["items"].append({
                            "product": item,
                            "qty": int(quantity),
                            "price": prices[item]
                        })
            
            # Generate PDF
            pdf_path = create_bill_pdf(bill_data, f"bill_{bill_data['bill_no']}.pdf")
            
            if pdf_path:
                messagebox.showinfo("Success", f"Bill printed successfully!\nSaved as: {pdf_path}")
            else:
                messagebox.showerror("Error", "Failed to print bill")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error printing bill: {str(e)}")

def main():
    print("Starting application...")
    root = None
    try:
        # Initialize the main window
        root = tk.Tk()
        root.title("MyBill Book - Retail Billing System")
        root.geometry("1280x700")
        root.resizable(True, True)
        
        # Set application icon
        try:
            root.iconbitmap('billicon.ico')
            print("Application icon set successfully")
        except Exception as e:
            print(f"Warning: Could not set application icon: {e}")
        
        print("Window created")
        
        # Connect to MongoDB
        print("Connecting to MongoDB...")
        bills_collection = connect_to_db()
        if bills_collection is None:
            messagebox.showerror("Error", "Failed to connect to MongoDB. Please check your connection.")
            root.destroy()
            return
        
        # Create the billing system
        print("Creating billing system...")
        app = BillingSystem(root, bills_collection)
        print("Billing system created")
        
        # Add maximize button functionality
        def toggle_fullscreen(event=None):
            root.attributes('-fullscreen', not root.attributes('-fullscreen'))
        
        # Bind F11 key to toggle fullscreen
        root.bind('<F11>', toggle_fullscreen)
        # Bind Escape key to exit fullscreen
        root.bind('<Escape>', lambda e: root.attributes('-fullscreen', False))
        
        # Start the main event loop
        print("Starting main event loop...")
        root.mainloop()
        print("Main loop ended")
        print("Application closed normally")
    except KeyboardInterrupt:
        print("\nApplication closed by user")
        if root and root.winfo_exists():
            root.destroy()
    except Exception as e:
        print(f"Exception caught: {e}")
        print(f"An error occurred: {e}")
        messagebox.showerror("Error", f"An error occurred: {e}")
        if root and root.winfo_exists():
            print("Window still exists, destroying due to error...")
            root.destroy()
    finally:
        print("Finally block executing")
        print("Application ended")

if __name__ == "__main__":
    main() 