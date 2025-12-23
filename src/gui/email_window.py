import tkinter as tk
from tkinter import messagebox
import os
from ..email.email_sender import send_email

class EmailWindow:
    def __init__(self, bill_text):
        self.bill_text = bill_text
        
        # Create email window
        self.window = tk.Toplevel()
        self.window.title("Send Bill by Email")
        self.window.geometry("400x500")
        self.window.resizable(False, False)
        
        # Recipient Email
        tk.Label(self.window, text="Recipient Email:", font=("Segoe UI", 10)).pack(pady=5)
        self.recipient_email = tk.Entry(self.window, width=40)
        self.recipient_email.pack(pady=5)
        
        # Preview area
        tk.Label(self.window, text="Bill Preview:", font=("Segoe UI", 10, "bold")).pack(pady=5)
        preview_frame = tk.Frame(self.window)
        preview_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Add scrollbar to preview
        scrollbar = tk.Scrollbar(preview_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.preview_text = tk.Text(preview_frame, height=10, width=40, yscrollcommand=scrollbar.set)
        self.preview_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.preview_text.yview)
        
        self.preview_text.insert(tk.END, bill_text)
        self.preview_text.config(state=tk.DISABLED)
        
        # Send button
        send_button = tk.Button(self.window, text="Send Email", command=self.send_email,
                              font=("Segoe UI", 10, "bold"), bg="#007ACC", fg="white",
                              width=15, relief=tk.FLAT)
        send_button.pack(pady=20)

    def send_email(self):
        recipient_email = self.recipient_email.get()
        
        if not recipient_email:
            messagebox.showerror("Error", "Please enter recipient email address")
            return
        
        try:
            # Send the email using credentials from .env
            if send_email(
                subject="Your Bill from Retail Store",
                body=self.bill_text,
                to_email=recipient_email
            ):
                messagebox.showinfo("Success", "Email sent successfully!")
                self.window.destroy()
            else:
                messagebox.showerror("Error", "Failed to send email. Please check your email configuration in .env file")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to send email: {str(e)}") 