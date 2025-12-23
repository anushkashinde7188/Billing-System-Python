"""Add Product UI."""
from __future__ import annotations
import customtkinter as ctk
from typing import Callable
from database import Database

CATEGORIES = ["General", "Grocery", "Cosmetics", "Electronics"]

class AddProductWindow(ctk.CTkToplevel):
    def __init__(self, master, on_close: Callable):
        super().__init__(master)
        self.title("Add Product")
        self.geometry("400x400")
        self.db = Database.get()
        self.on_close = on_close
        self._build()

    def _build(self):
        frame = ctk.CTkFrame(self, corner_radius=12)
        frame.pack(expand=True, fill="both", padx=20, pady=20)
        ctk.CTkLabel(frame, text="Add Product", font=("Arial", 18, "bold")).pack(pady=10)
        self.name_entry = ctk.CTkEntry(frame, placeholder_text="Product Name")
        self.name_entry.pack(pady=6, fill="x")
        self.price_entry = ctk.CTkEntry(frame, placeholder_text="Price")
        self.price_entry.pack(pady=6, fill="x")
        self.category_box = ctk.CTkComboBox(frame, values=CATEGORIES)
        self.category_box.set(CATEGORIES[0])
        self.category_box.pack(pady=6, fill="x")
        self.msg = ctk.CTkLabel(frame, text="")
        self.msg.pack(pady=4)
        ctk.CTkButton(frame, text="Save", corner_radius=18, command=self._save).pack(pady=10)
        ctk.CTkButton(frame, text="Close", corner_radius=18, fg_color="gray", command=self._close).pack(pady=4)

    def _save(self):
        name = self.name_entry.get().strip()
        price_txt = self.price_entry.get().strip()
        cat = self.category_box.get()
        try:
            price = float(price_txt)
        except ValueError:
            self.msg.configure(text="Invalid price", text_color="red")
            return
        if not name:
            self.msg.configure(text="Name required", text_color="red")
            return
        self.db.create_product(name, price, cat)
        self.msg.configure(text="Saved ✓", text_color="green")
        self.name_entry.delete(0, 'end')
        self.price_entry.delete(0, 'end')

    def _close(self):
        self.on_close()
        self.destroy()

if __name__ == "__main__":
    import customtkinter as ctk
    root = ctk.CTk()
    def done(): print("closed")
    AddProductWindow(root, done)
    root.mainloop()
