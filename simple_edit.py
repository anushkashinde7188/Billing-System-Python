"""Quick single product edit window (by ID)."""
from __future__ import annotations
import customtkinter as ctk
from database import Database

class SimpleEditWindow(ctk.CTkToplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Quick Edit Product")
        self.geometry("400x300")
        self.db = Database.get()
        self._build()

    def _build(self):
        frame = ctk.CTkFrame(self, corner_radius=12)
        frame.pack(expand=True, fill="both", padx=20, pady=20)
        self.id_entry = ctk.CTkEntry(frame, placeholder_text="Product _id")
        self.id_entry.pack(pady=6, fill="x")
        self.name_entry = ctk.CTkEntry(frame, placeholder_text="Name")
        self.name_entry.pack(pady=6, fill="x")
        self.price_entry = ctk.CTkEntry(frame, placeholder_text="Price")
        self.price_entry.pack(pady=6, fill="x")
        self.category_entry = ctk.CTkEntry(frame, placeholder_text="Category")
        self.category_entry.pack(pady=6, fill="x")
        self.msg = ctk.CTkLabel(frame, text="")
        self.msg.pack(pady=4)
        ctk.CTkButton(frame, text="Load", corner_radius=18, command=self._load).pack(pady=4)
        ctk.CTkButton(frame, text="Save", corner_radius=18, command=self._save).pack(pady=4)

    def _load(self):
        pid = self.id_entry.get().strip()
        from bson import ObjectId
        try:
            doc = self.db.products.find_one({"_id": ObjectId(pid)})
        except Exception:
            self.msg.configure(text="Invalid ID", text_color="red")
            return
        if not doc:
            self.msg.configure(text="Not found", text_color="red")
            return
        self.name_entry.delete(0,'end'); self.name_entry.insert(0, doc['name'])
        self.price_entry.delete(0,'end'); self.price_entry.insert(0, str(doc['price']))
        self.category_entry.delete(0,'end'); self.category_entry.insert(0, doc['category'])
        self.msg.configure(text="Loaded", text_color="green")

    def _save(self):
        pid = self.id_entry.get().strip()
        name = self.name_entry.get().strip()
        category = self.category_entry.get().strip()
        price_txt = self.price_entry.get().strip()
        from bson import ObjectId
        try:
            price = float(price_txt)
        except ValueError:
            self.msg.configure(text="Bad price", text_color="red")
            return
        try:
            oid = ObjectId(pid)
        except Exception:
            self.msg.configure(text="Bad ID", text_color="red")
            return
        res = self.db.products.update_one({"_id": oid}, {"$set": {"name": name, "price": price, "category": category}})
        if res.modified_count == 1:
            self.msg.configure(text="Saved", text_color="green")
        else:
            self.msg.configure(text="No change", text_color="orange")

if __name__ == "__main__":
    root = ctk.CTk(); SimpleEditWindow(root); root.mainloop()
