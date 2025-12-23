"""Application entrypoint for Phase 1 Billing System.
Starts Auth window; upon login opens Dashboard with navigation.
"""
from auth import AuthWindow
from dashboard import DashboardWindow
from add_product import AddProductWindow
from manage_products import ManageProductsWindow
from simple_edit import SimpleEditWindow
from billing import BillingWindow
import customtkinter as ctk
from billing import BillingPage
from database import Database
import inspect
import os
from PIL import Image

EXTENDED_CATEGORIES = [
    "Grains & Rice","Pulses & Dal","Sugar & Sweeteners","Salt, Oil & Spices",
    "Snacks & Biscuits","Dairy Products","Bakery Items","Chocolates & Sweets",
    "Cleaning Supplies","Personal Care","Vegetables","Fruits",
    "Packaged Food","Beverages","Others"
]

CATEGORIES = [
    "Grocery","Vegetables","Fruits","Dairy","Snacks","Beverages",
    "Personal Care","Household Items","Bakery","Others"
]

class RegisterPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="#242424")
        self.app = app
        self.grid(row=0, column=0, sticky="nsew")
        master.grid_rowconfigure(0, weight=1)
        master.grid_columnconfigure(0, weight=1)

        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(expand=True)

        self.card = ctk.CTkFrame(container, fg_color="#1f2937", corner_radius=25)
        self.card.pack(padx=40, pady=40)

        # Logo
        if getattr(self.app, "icon_image", None):
            ctk.CTkLabel(self.card, image=self.app.icon_image, text="").pack(pady=(30, 8))
        else:
            fallback = ctk.CTkFrame(self.card, width=54, height=54, fg_color="#0A84FF", corner_radius=12)
            fallback.pack(pady=(30, 8))

        ctk.CTkLabel(self.card, text="Register", font=("Arial", 24, "bold")).pack(pady=(0, 20))

        # Rebuild card inputs: Full Name, Email, Password, Confirm Password
        self._entries = []
        self.name_entry = self._make_entry_row("Full Name", "👤")
        self.email_entry = self._make_entry_row("Email", "✉")
        self.pass_entry = self._make_entry_row("Password", "🔒", password=True)
        self.confirm_entry = self._make_entry_row("Confirm Password", "🔒", password=True)

        self.msg = ctk.CTkLabel(self.card, text="")
        self.msg.pack(pady=(6, 4))

        self.create_btn = ctk.CTkButton(self.card, text="Create Account", corner_radius=20,
                                        fg_color="#0A84FF", hover_color="#1C9DFF",
                                        command=self._do_register)
        self.create_btn.pack(fill="x", padx=12, pady=(10, 6))

        self.back_btn = ctk.CTkButton(self.card, text="Back to Login", corner_radius=20,
                                      fg_color="#0A84FF", hover_color="#1C9DFF",
                                      command=self._back)
        self.back_btn.pack(fill="x", padx=12, pady=(2, 10))

        self._center_card()

    def _center_card(self):
        self.update_idletasks()
        w, h = 360, 400
        self.card.configure(width=w, height=h)

    def _make_entry_row(self, placeholder, icon, password=False):
        row = ctk.CTkFrame(self.card, fg_color="transparent")
        row.pack(pady=6, padx=12, fill="x")
        icon_lbl = ctk.CTkLabel(row, text=icon, width=26, font=("Arial", 16))
        icon_lbl.pack(side="left", padx=(2, 6))
        entry = ctk.CTkEntry(row, placeholder_text=placeholder, width=240,
                             corner_radius=12, placeholder_text_color="#9ca3af",
                             font=("Arial", 14))
        if password:
            entry.configure(show="*")
        entry.pack(side="left", fill="x", expand=True)
        toggle = None
        if password:
            toggle = ctk.CTkButton(row, text="👁", width=34, height=30, corner_radius=8,
                                   fg_color="#334155", hover_color="#475569",
                                   command=lambda e=entry: self._toggle_password(e, toggle))
            toggle.pack(side="right", padx=(6, 2))
        entry.bind("<FocusIn>", lambda _e, en=entry: self._focus_glow(en, True))
        entry.bind("<FocusOut>", lambda _e, en=entry: self._focus_glow(en, False))
        self._entries.append(entry)
        return entry

    def _toggle_password(self, entry, btn):
        if not btn:
            return
        if entry.cget("show") == "*":
            entry.configure(show="")
            btn.configure(text="🙈")
        else:
            entry.configure(show="*")
            btn.configure(text="👁")

    def _focus_glow(self, entry, focus):
        entry.configure(border_color="#1C9DFF" if focus else "#3b3b3b")

    def _get_users_collection(self):
        if hasattr(self.app.db, "users"):
            return self.app.db.users
        if hasattr(self.app.db, "db") and self.app.db.db:
            return self.app.db.db.get_collection("users")
        if hasattr(self.app.db, "client"):
            try:
                return self.app.db.client.get_default_database()["users"]
            except Exception:
                pass
        return None

    def _do_register(self):
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        pwd = self.pass_entry.get().strip()
        confirm = self.confirm_entry.get().strip()
        if not all([name, email, pwd, confirm]):
            self.msg.configure(text="All fields required", text_color="red"); return
        if "@" not in email or "." not in email.split("@")[-1]:
            self.msg.configure(text="Invalid email", text_color="red"); return
        if pwd != confirm:
            self.msg.configure(text="Passwords do not match", text_color="red"); return
        if len(pwd) < 4:
            self.msg.configure(text="Password too short", text_color="red"); return
        coll = self._get_users_collection()
        if coll is None and not hasattr(self.app.db, "create_user"):
            self.msg.configure(text="User storage unavailable", text_color="red"); return
        try:
            if coll is not None:
                if coll.count_documents({"username": email}) > 0:
                    self.msg.configure(text="Email exists", text_color="orange"); return
        except Exception:
            pass
        hashed = pwd
        try:
            import bcrypt
            hashed = bcrypt.hashpw(pwd.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        except Exception:
            pass
        try:
            if coll is not None:
                coll.insert_one({"username": email, "name": name, "email": email, "password": hashed})
            else:
                # Fallback to create_user with signature detection
                import inspect
                sig = inspect.signature(self.app.db.create_user)
                params = [p for p in sig.parameters if p != "self"]
                if len(params) == 2:  # (username, password)
                    self.app.db.create_user(email, hashed)
                elif len(params) == 3:  # (username, password, name) or similar
                    self.app.db.create_user(email, hashed, name)
                elif len(params) == 4:  # (username, name, email, password)
                    self.app.db.create_user(email, name, email, hashed)
                else:
                    self.app.db.create_user(email, hashed)  # best effort
            self.msg.configure(text="Registered successfully", text_color="green")
            # Optional: auto-login
            # self.app.login_success({"name": name or email})
        except Exception as e:
            self.msg.configure(text=f"Fail: {e}", text_color="red")

    def _back(self):
        self.app.show_page(LoginPage, self.app)

class LoginPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="#242424")
        self.app = app
        # Mount with grid (not pack/place)
        self.grid(row=0, column=0, sticky="nsew")
        master.grid_rowconfigure(0, weight=1)
        master.grid_columnconfigure(0, weight=1)

        # Center container (pack inside this frame)
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(expand=True)

        # Card (replaces place usage)
        self.card = ctk.CTkFrame(container, fg_color="#1f2937", corner_radius=25)
        self.card.pack(padx=40, pady=40)

        # Logo (simple square)
        if getattr(self.app, "icon_image", None):
            ctk.CTkLabel(self.card, image=self.app.icon_image, text="").pack(pady=(30, 10))
        else:
            fallback_logo = ctk.CTkFrame(self.card, width=54, height=54, fg_color="#0A84FF", corner_radius=12)
            fallback_logo.pack(pady=(30, 10))
        ctk.CTkLabel(self.card, text="Billing System Login", font=("Arial", 24, "bold")).pack(pady=(0, 25))
        # Entry rows with icons
        self._entries = []
        self.user_entry = self._make_entry_row("Username", "👤")
        self.pass_entry = self._make_entry_row("Password", "🔒", password=True)
        # Removed: "Forgot Password?" label
        # ctk.CTkLabel(self.card, text="Forgot Password?", ...).pack(...)
        self.login_btn = ctk.CTkButton(self.card, text="Login", corner_radius=20,
                                       fg_color="#0A84FF", hover_color="#1C9DFF",
                                       command=self._do_login)
        self.login_btn.pack(fill="x", padx=10, pady=(20, 10))  # increased top padding
        self.register_btn = ctk.CTkButton(self.card, text="Register", corner_radius=20,
                                          fg_color="#0A84FF", hover_color="#1C9DFF",
                                          command=self.register_user)
        self.register_btn.pack(fill="x", padx=10)
        self.msg = ctk.CTkLabel(self.card, text="")
        self.msg.pack(pady=(14, 8))
        self._center_card()
    def _center_card(self):
        # Dynamically size card based on content
        self.update_idletasks()
        w = 360
        h = 440
        self.card.configure(width=w, height=h)
    def _make_entry_row(self, placeholder, icon, password=False):
        row = ctk.CTkFrame(self.card, fg_color="transparent")
        row.pack(pady=6, padx=10, fill="x")
        icon_lbl = ctk.CTkLabel(row, text=icon, width=26, font=("Arial", 16))
        icon_lbl.pack(side="left", padx=(2, 6))
        entry = ctk.CTkEntry(row,
                             placeholder_text=placeholder,
                             width=260,
                             corner_radius=12,
                             placeholder_text_color="#9ca3af",
                             font=("Arial", 14))
        if password:
            entry.configure(show="*")
        entry.pack(side="left", fill="x", expand=True)

        # Initialize toggle before possible creation
        toggle = None
        if password:
            toggle = ctk.CTkButton(row, text="👁", width=34, height=30, corner_radius=8,
                                   fg_color="#334155", hover_color="#475569",
                                   command=lambda e=entry: self._toggle_password(e, toggle))
            toggle.pack(side="right", padx=(6,2))

        # Focus glow bindings (unchanged)
        entry.bind("<FocusIn>", lambda _e, en=entry: self._focus_glow(en, True))
        entry.bind("<FocusOut>", lambda _e, en=entry: self._focus_glow(en, False))
        self._entries.append(entry)
        return entry
    def _toggle_password(self, entry, btn):
        if not btn:
            return
        if entry.cget("show") == "*":
            entry.configure(show="")
            btn.configure(text="🙈")
        else:
            entry.configure(show="*")
            btn.configure(text="👁")
    def _focus_glow(self, entry, focus):
        # Simulate glow by changing border and fg color subtly
        if focus:
            entry.configure(border_color="#1C9DFF")
        else:
            entry.configure(border_color="#3b3b3b")
    def register_user(self):
        self.app.show_page(RegisterPage, self.app)
    def _do_login(self):
        username = self.user_entry.get().strip()
        password = self.pass_entry.get().strip()
        if not username or not password:
            self.msg.configure(text="Missing credentials", text_color="red"); return
        user_doc = None
        coll = None
        try:
            if hasattr(self.app.db, "users"):
                coll = self.app.db.users
            elif hasattr(self.app.db, "db") and self.app.db.db:
                coll = self.app.db.db.get_collection("users")
            if coll is not None:
                user_doc = coll.find_one({"username": username})
        except Exception:
            user_doc = None
        ok = False
        if user_doc:
            stored = user_doc.get("password","")
            try:
                import bcrypt
                # If hashed (starts with $2) use bcrypt check; else plain compare
                if isinstance(stored, str) and stored.startswith("$2"):
                    ok = bcrypt.checkpw(password.encode("utf-8"), stored.encode("utf-8"))
                else:
                    ok = stored == password
            except Exception:
                ok = stored == password
        elif hasattr(self.app.db, "authenticate_user"):
            try:
                ok = bool(self.app.db.authenticate_user(username, password))
            except Exception:
                ok = False
        if ok:
            # Use name field if present, else username
            display_name = user_doc.get("name", username) if user_doc else username
            self.app.login_success({"name": display_name})
        else:
            self.msg.configure(text="Login failed", text_color="red")

class ProductsPage(ctk.CTkFrame):
    def __init__(self, master, db, on_change=None):
        super().__init__(master)
        self.grid(row=0, column=0, sticky="nsew")
        master.grid_rowconfigure(0, weight=1)
        master.grid_columnconfigure(0, weight=1)
        self.db = db
        self.on_change = on_change
        self.editing_id = None
        top = ctk.CTkFrame(self); top.pack(fill="x", padx=10, pady=10)
        # Filter dropdown
        self.filter_cat = ctk.CTkComboBox(top, values=["All"] + EXTENDED_CATEGORIES,
                                          command=lambda _v: self._refresh())
        self.filter_cat.set("All")
        self.filter_cat.pack(side="left", padx=4, pady=4)
        # Category for add/edit
        self.cat_entry = ctk.CTkComboBox(top, values=EXTENDED_CATEGORIES)
        self.cat_entry.set(EXTENDED_CATEGORIES[0])
        self.cat_entry.pack(side="left", padx=4, pady=4)
        self.name_entry = ctk.CTkEntry(top, placeholder_text="Product Name", width=160)
        self.name_entry.pack(side="left", padx=4, pady=4)
        self.price_entry = ctk.CTkEntry(top, placeholder_text="Price", width=90)
        self.price_entry.pack(side="left", padx=4, pady=4)
        self.add_btn = ctk.CTkButton(top, text="Add", command=self._add_or_update)
        self.add_btn.pack(side="left", padx=6)
        ctk.CTkButton(top, text="Refresh", command=self._refresh).pack(side="left", padx=6)
        self.msg = ctk.CTkLabel(top, text=""); self.msg.pack(side="left", padx=12)
        self.list_frame = ctk.CTkScrollableFrame(self); self.list_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self._refresh()
    def _add_or_update(self):
        name = self.name_entry.get().strip()
        price_txt = self.price_entry.get().strip()
        category = self.cat_entry.get().strip()
        if not name or not price_txt or not category:
            self.msg.configure(text="Missing fields", text_color="red"); return
        try:
            price = float(price_txt); assert price > 0
        except Exception:
            self.msg.configure(text="Bad price", text_color="red"); return
        try:
            if self.editing_id:
                # update
                if hasattr(self.db, "update_product"):
                    self.db.update_product(self.editing_id, {"name": name, "price": price, "category": category})
                else:
                    coll = self._get_products_collection()
                    coll.update_one({"_id": self.editing_id}, {"$set": {"name": name, "price": price, "category": category}})
                self.msg.configure(text="Updated", text_color="green")
                self.editing_id = None
                self.add_btn.configure(text="Add")
            else:
                # insert
                if hasattr(self.db, "create_product"):
                    self.db.create_product(name, price, category) if self._supports_sig() else self.db.create_product({"name": name, "price": price, "category": category})
                else:
                    self._get_products_collection().insert_one({"name": name, "price": price, "category": category})
                self.msg.configure(text="Added", text_color="green")
            self.name_entry.delete(0,'end'); self.price_entry.delete(0,'end')
            self.cat_entry.set(EXTENDED_CATEGORIES[0])
            self._refresh()
            if self.on_change: self.on_change()
        except Exception as e:
            self.msg.configure(text=f"Fail: {e}", text_color="red")
    def _supports_sig(self):
        import inspect
        try:
            sig = inspect.signature(self.db.create_product)
            return len([p for p in sig.parameters if p!="self"]) == 3
        except Exception:
            return False
    def _get_products_collection(self):
        if hasattr(self.db, "products"): return self.db.products
        if hasattr(self.db, "db") and self.db.db: return self.db.db.get_collection("products")
        if hasattr(self.db, "client"):
            try: return self.db.client.get_default_database()["products"]
            except Exception: pass
        raise RuntimeError("No collection")
    def _refresh(self):
        for w in self.list_frame.winfo_children(): w.destroy()
        cat_filter = self.filter_cat.get()
        try:
            if hasattr(self.db, "list_products"):
                products = self.db.list_products(None if cat_filter=="All" else cat_filter)
            else:
                coll = self._get_products_collection()
                q = {} if cat_filter=="All" else {"category": cat_filter}
                products = list(coll.find(q, {"name":1,"price":1,"category":1}))
        except Exception:
            products = []
        if not products:
            ctk.CTkLabel(self.list_frame, text="No products").pack(pady=10); return
        for p in products:
            row = ctk.CTkFrame(self.list_frame); row.pack(fill="x", padx=4, pady=2)
            ctk.CTkLabel(row, text=f"{p.get('name','')} | {p.get('category','')} | {p.get('price','')}").pack(side="left", padx=6)
            ctk.CTkButton(row, text="Edit", width=50, command=lambda doc=p: self._begin_edit(doc)).pack(side="right", padx=4)
            ctk.CTkButton(row, text="Del", width=50, fg_color="#d9534f",
                          command=lambda pid=p.get('_id'): self._delete(pid)).pack(side="right", padx=4)
    def _begin_edit(self, doc):
        self.editing_id = doc.get("_id")
        self.name_entry.delete(0,'end'); self.name_entry.insert(0, doc.get("name",""))
        self.price_entry.delete(0,'end'); self.price_entry.insert(0, str(doc.get("price","")))
        self.cat_entry.set(doc.get("category", EXTENDED_CATEGORIES[0]))
        self.add_btn.configure(text="Update")
    def _delete(self, pid):
        if not pid: return
        try:
            if hasattr(self.db, "delete_product"):
                self.db.delete_product(pid)
            else:
                self._get_products_collection().delete_one({"_id": pid})
            self.msg.configure(text="Deleted", text_color="green")
            self._refresh()
            if self.on_change: self.on_change()
        except Exception as e:
            self.msg.configure(text=f"Del fail: {e}", text_color="red")

class BillingPage(BillingPage):  # if alias not already imported, ignore; ensures show/hide accessible
    pass

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Billing System")
        self.geometry("1100x680")
        self.configure(fg_color="#242424")  # dark background
        self.minsize(1000, 600)
        self.db = Database.get()
        try:
            self.db.seed_products()
        except Exception:
            pass
        self.user = None
        self.icon_image = None
        self.icon_path = os.path.join(os.path.dirname(__file__), "billicon.ico")
        try:
            if os.path.isfile(self.icon_path):
                self.iconbitmap(self.icon_path)  # window icon
                img = Image.open(self.icon_path)
                self.icon_image = ctk.CTkImage(light_image=img, dark_image=img, size=(64, 64))
        except Exception:
            self.icon_image = None
        # GRID LAYOUT (replaces pack usage)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=0)   # sidebar / brand panel
        self.grid_columnconfigure(1, weight=1)   # content area

        self.brand_panel = ctk.CTkFrame(self, width=360, fg_color="#1f2937", corner_radius=0)
        self.brand_panel.grid(row=0, column=0, sticky="ns")
        self._build_brand_panel_initial()

        self.content = ctk.CTkFrame(self, fg_color="#242424")
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        # Instantiate login page using grid
        self.login_page = LoginPage(self.content, self)

        # Pages dictionary no longer needed for initial state
        self.pages = {}
        self.current = None

    def get_display_name(self):
        name = (self.user or {}).get("name","")
        return name.split("@")[0] if "@" in name else name

    def _build_brand_panel_initial(self):
        for w in self.brand_panel.winfo_children():
            w.destroy()
        # Login/landing branding
        logo_holder = ctk.CTkFrame(self.brand_panel, fg_color="transparent")
        logo_holder.pack(pady=30)
        ctk.CTkLabel(logo_holder, image=self.icon_image, text="").pack() if self.icon_image else None
        ctk.CTkLabel(self.brand_panel, text="Billing System", font=("Arial", 28, "bold")).pack(pady=(10, 4))
        ctk.CTkLabel(self.brand_panel,
                     text="Effortless billing & inventory\nManage products and invoices fast.",
                     justify="left", font=("Arial", 14)).pack(pady=10, padx=30, anchor="w")

    def _build_brand_panel_logged_in(self):
        for w in self.brand_panel.winfo_children():
            w.destroy()
        top = ctk.CTkFrame(self.brand_panel, fg_color="transparent")
        top.pack(pady=24)
        ctk.CTkLabel(top, image=self.icon_image, text="").pack() if self.icon_image else None
        ctk.CTkLabel(self.brand_panel, text=f"Welcome {self.get_display_name()}",
                     font=("Arial", 20, "bold")).pack(pady=(4, 12))
        nav = ctk.CTkFrame(self.brand_panel, fg_color="transparent")
        nav.pack(fill="x", padx=12, pady=6)
        ctk.CTkButton(nav, text="Billing", command=lambda: self.show_page(BillingPage, self.user)).pack(fill="x", pady=4)
        ctk.CTkButton(nav, text="Products", command=lambda: self.show_page(ProductsPage, self.db, self._billing_update_callback())).pack(fill="x", pady=4)
        ctk.CTkButton(nav, text="Logout", fg_color="#d9534f", hover_color="#c0392b",
                      command=self.logout).pack(fill="x", pady=(12,4))

    def logout(self):
        self.user = None
        for w in self.content.winfo_children():
            w.destroy()
        self._build_brand_panel_initial()
        self.login_page = LoginPage(self.content, self)
        self.current = self.login_page

    def show_page(self, page_class, *args):
        """Destroy existing content children and show new page."""
        for w in self.content.winfo_children():
            w.destroy()
        page = page_class(self.content, *args)
        # Ensure grid fill
        if hasattr(page, 'grid'):
            page.grid(row=0, column=0, sticky="nsew")
        self.current = page
        return page

    def show_login(self):
        if self.register_page:
            self.register_page.pack_forget()
        self.login_page.pack(fill="both", expand=True)
    def show_register(self):
        if not self.register_page:
            self.register_page = RegisterPage(self.content, self)
        self.login_page.pack_forget()
        self.register_page.pack(fill="both", expand=True)
    def login_success(self, user):
        self.user = user
        self.show_page(BillingPage, user)
        self._build_brand_panel_logged_in()

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

if __name__ == "__main__":
    print("[INFO] Starting Billing System UI...")
    try:
        app = App()
        print("[INFO] App window created.")
        # Defensive: ensure mainloop is not accidentally skipped
        app.mainloop()
        print("[INFO] App closed.")
    except Exception as e:
        import traceback
        print("[ERROR] Application failed to start:", e)
        traceback.print_exc()
