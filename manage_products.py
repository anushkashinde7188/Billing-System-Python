"""Manage Products UI: list, update, delete."""
from __future__ import annotations
import customtkinter as ctk
from typing import List, Dict
from database import Database

class ManageProductsWindow(ctk.CTkToplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Manage Products")
        self.geometry("600x500")
        self.db = Database.get()
        self.products: List[Dict] = []
        self._build()
        self._load()

    def _build(self):
        top = ctk.CTkFrame(self, corner_radius=12)
        top.pack(fill="x", padx=10, pady=10)
        ctk.CTkButton(top, text="Refresh", corner_radius=18, command=self._load).pack(side="left", padx=6)

        list_frame = ctk.CTkFrame(self, corner_radius=12)
        list_frame.pack(expand=True, fill="both", padx=10, pady=10)
        self.listbox = ctk.CTkScrollableFrame(list_frame)
        self.listbox.pack(expand=True, fill="both")

        edit_frame = ctk.CTkFrame(self, corner_radius=12)
        edit_frame.pack(fill="x", padx=10, pady=10)
        self.name_entry = ctk.CTkEntry(edit_frame, placeholder_text="Name")
        self.name_entry.pack(side="left", padx=4, pady=4)
        self.price_entry = ctk.CTkEntry(edit_frame, placeholder_text="Price", width=100)
        self.price_entry.pack(side="left", padx=4, pady=4)
        self.category_entry = ctk.CTkEntry(edit_frame, placeholder_text="Category", width=120)
        self.category_entry.pack(side="left", padx=4, pady=4)
        ctk.CTkButton(edit_frame, text="Update", corner_radius=18, command=self._update_selected).pack(side="left", padx=6)
        ctk.CTkButton(edit_frame, text="Delete", corner_radius=18, fg_color="#d9534f", command=self._delete_selected).pack(side="left", padx=6)
        self.msg = ctk.CTkLabel(edit_frame, text="")
        self.msg.pack(side="left", padx=6)

    def _load(self):
        for w in self.listbox.winfo_children():
            w.destroy()
        self.products = self.db.list_products()
        for p in self.products:
            row = ctk.CTkFrame(self.listbox)
            row.pack(fill="x", padx=4, pady=2)
            txt = f"{p['_id']} | {p['name']} | {p['category']} | {p['price']:.2f}"
            btn = ctk.CTkButton(row, text=txt, corner_radius=12, fg_color="transparent", text_color="white", border_width=1, border_color="#555", command=lambda prod=p: self._select(prod))
            btn.pack(fill="x")

    def _select(self, p: Dict):
        self.selected_id = str(p["_id"])
        self.name_entry.delete(0, 'end'); self.name_entry.insert(0, p['name'])
        self.price_entry.delete(0, 'end'); self.price_entry.insert(0, str(p['price']))
        self.category_entry.delete(0, 'end'); self.category_entry.insert(0, p['category'])
        self.msg.configure(text=f"Selected {p['name']}")

    def _update_selected(self):
        if not getattr(self, 'selected_id', None):
            self.msg.configure(text="Select a product", text_color="red")
            return
        name = self.name_entry.get().strip()
        category = self.category_entry.get().strip()
        price_txt = self.price_entry.get().strip()
        try:
            price = float(price_txt)
        except ValueError:
            self.msg.configure(text="Invalid price", text_color="red")
            return
        res = self.db.update_product(self.selected_id, name, price, category)
        if res.get("ok"):
            self.msg.configure(text="Updated", text_color="green")
            self._load()
        else:
            self.msg.configure(text="Failed", text_color="red")

    def _delete_selected(self):
        if not getattr(self, 'selected_id', None):
            self.msg.configure(text="Select a product", text_color="red")
            return
        res = self.db.delete_product(self.selected_id)
        if res.get("ok"):
            self.msg.configure(text="Deleted", text_color="green")
            self._load()
        else:
            self.msg.configure(text="Delete failed", text_color="red")

if __name__ == "__main__":
    root = ctk.CTk()
    ManageProductsWindow(root)
    root.mainloop()
