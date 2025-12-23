"""Authentication UI: Login & Register using CustomTkinter and bcrypt."""
from __future__ import annotations
import customtkinter as ctk
from typing import Callable, Optional
from database import Database
from utils import hash_password, verify_password, valid_email

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class AuthWindow(ctk.CTk):
    def __init__(self, on_login: Callable[[dict], None]):
        super().__init__()
        self.title("Login - Billing System")
        self.geometry("500x420")
        self.resizable(False, False)
        self.db = Database.get()
        self.on_login = on_login
        self._build_login()

    def _clear(self):
        for w in self.winfo_children():
            w.destroy()

    def _build_login(self):
        self._clear()
        frame = ctk.CTkFrame(self, corner_radius=12)
        frame.pack(expand=True, fill="both", padx=30, pady=30)

        ctk.CTkLabel(frame, text="Login", font=("Arial", 24, "bold")).pack(pady=(10,20))
        self.login_email = ctk.CTkEntry(frame, placeholder_text="Email")
        self.login_email.pack(pady=8, fill="x", padx=10)
        self.login_password = ctk.CTkEntry(frame, placeholder_text="Password", show="*")
        self.login_password.pack(pady=8, fill="x", padx=10)
        self.login_msg = ctk.CTkLabel(frame, text="", text_color="red")
        self.login_msg.pack(pady=4)

        ctk.CTkButton(frame, text="Login", corner_radius=20, command=self._do_login).pack(pady=10)
        ctk.CTkButton(frame, text="Register", corner_radius=20, fg_color="transparent", border_width=1, border_color="gray", command=self._build_register).pack(pady=4)

    def _build_register(self):
        self._clear()
        frame = ctk.CTkFrame(self, corner_radius=12)
        frame.pack(expand=True, fill="both", padx=30, pady=30)
        ctk.CTkLabel(frame, text="Register", font=("Arial", 24, "bold")).pack(pady=(10,20))
        self.reg_name = ctk.CTkEntry(frame, placeholder_text="Name")
        self.reg_name.pack(pady=6, fill="x", padx=10)
        self.reg_email = ctk.CTkEntry(frame, placeholder_text="Email")
        self.reg_email.pack(pady=6, fill="x", padx=10)
        self.reg_password = ctk.CTkEntry(frame, placeholder_text="Password", show="*")
        self.reg_password.pack(pady=6, fill="x", padx=10)
        self.reg_msg = ctk.CTkLabel(frame, text="", text_color="red")
        self.reg_msg.pack(pady=4)
        ctk.CTkButton(frame, text="Create Account", corner_radius=20, command=self._do_register).pack(pady=10)
        ctk.CTkButton(frame, text="Back to Login", corner_radius=20, fg_color="transparent", border_width=1, border_color="gray", command=self._build_login).pack(pady=4)

    def _do_login(self):
        email = self.login_email.get().strip().lower()
        pwd = self.login_password.get().strip()
        if not email or not pwd:
            self.login_msg.configure(text="Fill all fields")
            return
        user = self.db.get_user_by_email(email)
        if not user or not verify_password(pwd, user.get("password_hash", "")):
            self.login_msg.configure(text="Invalid credentials")
            return
        self.on_login(user)
        self.destroy()

    def _do_register(self):
        name = self.reg_name.get().strip()
        email = self.reg_email.get().strip().lower()
        pwd = self.reg_password.get().strip()
        if not (name and email and pwd):
            self.reg_msg.configure(text="All fields required")
            return
        if not valid_email(email):
            self.reg_msg.configure(text="Invalid email format")
            return
        res = self.db.create_user(name, email, hash_password(pwd))
        if not res.get("ok"):
            self.reg_msg.configure(text=res.get("error", "Failed"))
            return
        self._build_login()


if __name__ == "__main__":
    def _print(u):
        print("Logged in as", u["email"])
    app = AuthWindow(_print)
    app.mainloop()
