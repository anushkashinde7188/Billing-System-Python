"""Email service to send bill PDFs via Gmail SMTP (App Password required)."""
from __future__ import annotations
import os
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()

SMTP_HOST = os.getenv("EMAIL_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("EMAIL_PORT", "587"))
SMTP_USER = os.getenv("EMAIL_USER", "")
SMTP_PASS = os.getenv("EMAIL_PASSWORD", "")  # App password

class EmailService:
    def __init__(self):
        self.host = SMTP_HOST
        self.port = SMTP_PORT
        self.user = SMTP_USER
        self.password = SMTP_PASS

    def send_bill(self, to_email: str, bill_no: str, pdf_path: str) -> bool:
        if not (self.user and self.password):
            return False
        try:
            msg = EmailMessage()
            msg["Subject"] = f"Invoice #{bill_no}"
            msg["From"] = self.user
            msg["To"] = to_email
            msg.set_content(f"Please find attached your invoice #{bill_no}.")
            with open(pdf_path, "rb") as f:
                data = f.read()
            msg.add_attachment(data, maintype="application", subtype="pdf", filename=os.path.basename(pdf_path))
            with smtplib.SMTP(self.host, self.port) as server:
                server.starttls()
                server.login(self.user, self.password)
                server.send_message(msg)
            return True
        except Exception:
            return False

if __name__ == "__main__":
    svc = EmailService()
    print("Configured user:", bool(svc.user))
