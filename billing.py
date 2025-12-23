"""Billing UI: select products, quantities, generate bill, save, PDF, email.
Embedded version (CTkFrame) to keep everything in one window."""
from __future__ import annotations
import customtkinter as ctk
from typing import Dict, List
from database import Database  # ensure EXTENDED_CATEGORIES accessible if needed
from utils import generate_bill_number, format_currency
from email_service import EmailService
try:
    from pdf_service import generate_bill_pdf
except ImportError:
    def generate_bill_pdf(bill):
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        import os
        fn = f"bill_{bill['bill_no']}.pdf"
        c = canvas.Canvas(fn, pagesize=A4)
        y = 800
        c.drawString(40, y, f"Bill #: {bill['bill_no']}"); y -= 20
        c.drawString(40, y, f"Customer: {bill.get('customer_name','')}"); y -= 20
        c.drawString(40, y, f"Phone: {bill.get('phone','')}"); y -= 30
        for it in bill['items']:
            c.drawString(40, y, f"{it['name']} x {it['qty']} = {format_currency(it['total'])}")
            y -= 16
        y -= 12
        c.drawString(40, y, f"Grand Total: {format_currency(bill['grand_total'])}")
        c.showPage(); c.save()
        return os.path.abspath(fn)

EXTENDED_CATEGORIES = [
    "Grains & Rice","Pulses & Dal","Sugar & Sweeteners","Salt, Oil & Spices",
    "Snacks & Biscuits","Dairy Products","Bakery Items","Chocolates & Sweets",
    "Cleaning Supplies","Personal Care","Vegetables","Fruits",
    "Packaged Food","Beverages","Others"
]

class BillingWindow(ctk.CTkFrame):
    def __init__(self, master, user: Dict):
        super().__init__(master)
        self.user = user
        self.db = Database.get()
        self.cart: List[Dict] = []
        self.products = []
        self.email_service = EmailService()
        self.bill_no = generate_bill_number()
        self.preview_box = None
        self._build()
        self._refresh_products()
        self._update_preview()

    def show(self):
        self.pack(fill="both", expand=True)
        self._refresh_products()
        self._update_preview()

    def hide(self):
        self.pack_forget()

    def _build(self):
        top = ctk.CTkFrame(self, corner_radius=12); top.pack(fill="x", padx=10, pady=10)
        display_name = self.user.get("name","")
        if "@" in display_name:
            display_name = display_name.split("@")[0]
        ctk.CTkLabel(top, text=f"Bill #: {self.bill_no}", font=("Arial", 16, "bold")).pack(side="left", padx=6)
        ctk.CTkLabel(top, text=f"User: {display_name}", font=("Arial", 12)).pack(side="right", padx=6)

        cust = ctk.CTkFrame(self, corner_radius=12); cust.pack(fill="x", padx=10, pady=5)
        self.cust_name = ctk.CTkEntry(cust, placeholder_text="Customer Name"); self.cust_name.pack(side="left", padx=4, pady=4)
        self.cust_phone = ctk.CTkEntry(cust, placeholder_text="Phone"); self.cust_phone.pack(side="left", padx=4, pady=4)
        self.cust_phone.bind("<KeyRelease>", self._limit_phone)
        self.cust_email = ctk.CTkEntry(cust, placeholder_text="Email"); self.cust_email.pack(side="left", padx=4, pady=4)
        self.cust_name.bind("<KeyRelease>", lambda _e: self._update_preview())
        self.cust_email.bind("<KeyRelease>", lambda _e: self._update_preview())

        prod = ctk.CTkFrame(self, corner_radius=12); prod.pack(fill="x", padx=10, pady=5)
        self.category_box = ctk.CTkComboBox(prod, values=EXTENDED_CATEGORIES, command=lambda _sel: self._on_category_change())
        self.category_box.set(EXTENDED_CATEGORIES[0])
        self.category_box.pack(side="left", padx=4, pady=4)
        self.product_box = ctk.CTkComboBox(prod, values=["No products"])
        self.product_box.pack(side="left", padx=4, pady=4)
        self.qty_entry = ctk.CTkEntry(prod, placeholder_text="Qty", width=60); self.qty_entry.pack(side="left", padx=4, pady=4)
        ctk.CTkButton(prod, text="Add Item", corner_radius=18, command=self._add_item).pack(side="left", padx=6)
        ctk.CTkButton(prod, text="Refresh Products", corner_radius=18, command=self._refresh_products).pack(side="left", padx=6)
        self.msg = ctk.CTkLabel(prod, text=""); self.msg.pack(side="left", padx=10)

        body = ctk.CTkFrame(self, corner_radius=12); body.pack(expand=True, fill="both", padx=10, pady=10)
        self.cart_frame = ctk.CTkScrollableFrame(body); self.cart_frame.pack(expand=True, fill="both")

        preview = ctk.CTkFrame(self, corner_radius=12); preview.pack(fill="x", padx=10, pady=(0,10))
        ctk.CTkLabel(preview, text="Bill Preview", font=("Arial", 15, "bold")).pack(anchor="w", padx=6, pady=(6,2))
        self.preview_box = ctk.CTkTextbox(preview, height=180); self.preview_box.pack(fill="x", padx=6, pady=6)

        actions = ctk.CTkFrame(self, corner_radius=12); actions.pack(fill="x", padx=10, pady=10)
        self.btn_save = ctk.CTkButton(actions, text="Generate & Save", corner_radius=18, command=self._generate_save); self.btn_save.pack(side="left", padx=6)
        self.btn_pdf = ctk.CTkButton(actions, text="PDF", corner_radius=18, command=self._pdf); self.btn_pdf.pack(side="left", padx=6)
        self.btn_email = ctk.CTkButton(actions, text="Email PDF", corner_radius=18, command=self._email_pdf); self.btn_email.pack(side="left", padx=6)
        ctk.CTkButton(actions, text="Clear", corner_radius=18, fg_color="#d9534f", command=self._clear).pack(side="left", padx=6)
        self.total_lbl = ctk.CTkLabel(actions, text="Total: 0.00"); self.total_lbl.pack(side="left", padx=16)

    def _on_category_change(self):
        self._load_products_for_category()

    def _load_products_for_category(self):
        cat = self.category_box.get()
        try:
            if hasattr(self.db, "list_products"):
                self.products = self.db.list_products(category=cat)
            else:
                self.products = [p for p in self.products if p.get("category")==cat]
        except Exception:
            self.products = []
        names = [p['name'] for p in self.products] or ["No products"]
        self.product_box.configure(values=names)
        if names and names[0] != "No products":
            self.product_box.set(names[0])
        self._update_preview()

    def _refresh_products(self):
        # Now loads all then filters current category
        try:
            if hasattr(self.db, "list_products"):
                all_products = self.db.list_products()
            else:
                coll = getattr(self.db, "products", None)
                if coll is None and hasattr(self.db, "db") and self.db.db:
                    coll = self.db.db.get_collection("products")
                all_products = list(coll.find({}, {"name":1,"price":1,"category":1})) if coll else []
        except Exception:
            all_products = []
        self.products = all_products
        self._load_products_for_category()

    def external_products_updated(self):
        self._refresh_products()
        # retain selected category
        self._update_preview()

    def _add_item(self):
        name = self.product_box.get()
        qty_txt = self.qty_entry.get().strip() or "1"
        try: qty = int(qty_txt)
        except ValueError: self.msg.configure(text="Bad qty", text_color="red"); return
        prod = next((p for p in self.products if p.get('name') == name), None)
        if not prod: self.msg.configure(text="No product", text_color="red"); return
        item = {"name": prod['name'], "price": float(prod['price']), "qty": qty, "total": float(prod['price']) * qty}
        self.cart.append(item)
        self.qty_entry.delete(0,'end')
        self.msg.configure(text="Added", text_color="green")
        self._render_cart()

    def _render_cart(self):
        for w in self.cart_frame.winfo_children(): w.destroy()
        for i, it in enumerate(self.cart):
            row = ctk.CTkFrame(self.cart_frame); row.pack(fill="x", padx=4, pady=2)
            ctk.CTkLabel(row, text=f"{it['name']} x {it['qty']} = {format_currency(it['total'])}").pack(side="left", padx=6)
            ctk.CTkButton(row, text="X", width=30, fg_color="#d9534f", corner_radius=12,
                          command=lambda idx=i: self._remove(idx)).pack(side="right", padx=4)
        self._update_total()
        self._update_preview()
        self._update_actions()

    def _remove(self, idx:int):
        if 0 <= idx < len(self.cart):
            self.cart.pop(idx)
            self._render_cart()

    def _update_total(self):
        total = sum(i['total'] for i in self.cart)
        self.total_lbl.configure(text=f"Total: {format_currency(total)}")

    def _limit_phone(self, _e=None):
        raw = ''.join(ch for ch in self.cust_phone.get() if ch.isdigit())[:10]
        self.cust_phone.delete(0,'end'); self.cust_phone.insert(0, raw)
        self._update_preview()

    def _valid_phone(self):
        ph = self.cust_phone.get().strip()
        return len(ph) == 10 and ph.isdigit()

    def _update_actions(self):
        has = bool(self.cart)
        dim = "#666666"
        for b in (self.btn_save, self.btn_pdf, self.btn_email):
            b.configure(fg_color=None if has else dim)

    def _bill_doc(self):
        return {
            "bill_no": self.bill_no,
            "customer_name": self.cust_name.get().strip(),
            "phone": self.cust_phone.get().strip(),
            "email": self.cust_email.get().strip(),
            "items": [
                {"name": it["name"], "price": round(float(it["price"]),2),
                 "qty": int(it["qty"]), "total": round(float(it["total"]),2)}
                for it in self.cart
            ],
            "grand_total": round(sum(float(i['total']) for i in self.cart), 2),
        }

    def _update_preview(self):
        if not self.preview_box: return
        bill = self._bill_doc()
        lines = [
            f"Bill #: {bill['bill_no']}",
            f"Customer: {bill['customer_name']}",
            f"Phone: {bill['phone']}",
            f"Email: {bill['email']}",
            "",
            "Items:"
        ]
        if bill["items"]:
            header = f"{'Name':20} {'Qty':>4} {'Price':>10} {'Total':>10}"
            lines += [header, "-"*len(header)]
            for it in bill["items"]:
                lines.append(f"{it['name'][:20]:20} {it['qty']:>4} {format_currency(it['price']):>10} {format_currency(it['total']):>10}")
        else:
            lines.append("(no items)")
        lines.append("")
        lines.append(f"Grand Total: {format_currency(bill['grand_total'])}")
        self.preview_box.delete("1.0","end")
        self.preview_box.insert("1.0","\n".join(lines))

    def _persist_bill(self, doc):
        try:
            if hasattr(self.db, "create_bill"):
                return self.db.create_bill(doc)
            coll = getattr(self.db, "bills", None)
            if coll is None and hasattr(self.db, "db") and self.db.db:
                coll = self.db.db.get_collection("bills")
            if coll: return coll.insert_one(doc)
            raise RuntimeError("No bill collection")
        except Exception as e:
            raise e

    def _generate_save(self):
        if not self.cart: self.msg.configure(text="Cart empty", text_color="red"); return
        if not self._valid_phone(): self.msg.configure(text="Phone invalid", text_color="red"); return
        bill = self._bill_doc()
        try:
            self._persist_bill(bill)
            self.msg.configure(text="Bill saved", text_color="green")
        except Exception as e:
            self.msg.configure(text=f"Save failed: {e}", text_color="red")

    def _pdf(self):
        if not self.cart: self.msg.configure(text="Cart empty", text_color="red"); return
        if not self._valid_phone(): self.msg.configure(text="Phone invalid", text_color="red"); return
        try:
            path = generate_bill_pdf(self._bill_doc())
            self.msg.configure(text=f"PDF: {path}", text_color="green")
        except Exception as e:
            self.msg.configure(text=f"PDF failed: {e}", text_color="red")

    def _email_pdf(self):
        if not self.cart: self.msg.configure(text="Cart empty", text_color="red"); return
        if not self._valid_phone(): self.msg.configure(text="Phone invalid", text_color="red"); return
        bill = self._bill_doc()
        if not bill["email"]:
            self.msg.configure(text="No email", text_color="orange"); return
        try:
            path = generate_bill_pdf(bill)
        except Exception as e:
            self.msg.configure(text=f"PDF failed: {e}", text_color="red"); return
        try:
            sent = False
            if hasattr(self.email_service, "send_bill"):
                sent = self.email_service.send_bill(bill["email"], bill["bill_no"], path)
            elif hasattr(self.email_service, "send"):
                sent = self.email_service.send(bill["email"], f"Bill {bill['bill_no']}", "Attached bill.", [path])
            self.msg.configure(text="Email sent" if sent else "Email failed",
                               text_color="green" if sent else "red")
        except Exception as e:
            self.msg.configure(text=f"Email error: {e}", text_color="red")

    def _clear(self):
        self.cart.clear()
        self._render_cart()
        self.msg.configure(text="Cleared", text_color="green")

BillingPage = BillingWindow
