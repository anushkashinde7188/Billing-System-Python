"""Dashboard UI showing navigation and sales analytics."""
from __future__ import annotations
import customtkinter as ctk
from typing import Callable, Dict
from database import Database

class DashboardWindow(ctk.CTk):
    def __init__(self, user: Dict, on_open_add: Callable, on_open_manage: Callable, on_open_bill: Callable, on_logout: Callable):
        super().__init__()
        self.title("Dashboard - Billing System")
        self.geometry("700x500")
        self.user = user
        self.db = Database.get()
        self.on_open_add = on_open_add
        self.on_open_manage = on_open_manage
        self.on_open_bill = on_open_bill
        self.on_logout = on_logout
        self._build()
        self._refresh_analytics()

    def _build(self):
        top = ctk.CTkFrame(self, corner_radius=12)
        top.pack(fill="x", padx=10, pady=10)
        ctk.CTkLabel(top, text=f"Welcome, {self.user.get('name','User')}", font=("Arial", 20, "bold")).pack(side="left", padx=10)
        ctk.CTkButton(top, text="Logout", command=self._logout, corner_radius=18, fg_color="#d9534f").pack(side="right", padx=10)

        nav = ctk.CTkFrame(self, corner_radius=12)
        nav.pack(fill="x", padx=10)
        ctk.CTkButton(nav, text="Add Product", corner_radius=18, command=self._open_add).pack(side="left", padx=6, pady=6)
        ctk.CTkButton(nav, text="Manage Products", corner_radius=18, command=self._open_manage).pack(side="left", padx=6, pady=6)
        ctk.CTkButton(nav, text="Create Bill", corner_radius=18, command=self._open_bill).pack(side="left", padx=6, pady=6)

        self.analytics_frame = ctk.CTkFrame(self, corner_radius=12)
        self.analytics_frame.pack(expand=True, fill="both", padx=10, pady=10)
        ctk.CTkLabel(self.analytics_frame, text="Sales Analytics", font=("Arial", 18, "bold")).pack(pady=10)
        self.today_lbl = ctk.CTkLabel(self.analytics_frame, text="Today: 0.00")
        self.today_lbl.pack(pady=4)
        self.month_lbl = ctk.CTkLabel(self.analytics_frame, text="Month: 0.00")
        self.month_lbl.pack(pady=4)
        self.year_lbl = ctk.CTkLabel(self.analytics_frame, text="Year: 0.00")
        self.year_lbl.pack(pady=4)
        ctk.CTkButton(self.analytics_frame, text="Refresh", corner_radius=18, command=self._refresh_analytics).pack(pady=10)

    def _refresh_analytics(self):
        data = self.db.sales_analytics()
        self.today_lbl.configure(text=f"Today: {data['today']:.2f}")
        self.month_lbl.configure(text=f"Month: {data['month']:.2f}")
        self.year_lbl.configure(text=f"Year: {data['year']:.2f}")

    def _open_add(self):
        self.on_open_add(self)

    def _open_manage(self):
        self.on_open_manage(self)

    def _open_bill(self):
        self.on_open_bill(self)

    def _logout(self):
        self.on_logout()
        self.destroy()

if __name__ == "__main__":
    def dummy(*a, **k): pass
    app = DashboardWindow({"name": "Test"}, dummy, dummy, dummy, lambda: print("logout"))
    app.mainloop()
