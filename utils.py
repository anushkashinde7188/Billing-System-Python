"""Utility helpers for Phase 1 Billing System."""
from __future__ import annotations
import re
import time
import random
from datetime import datetime
from typing import Any
import bcrypt

BILL_PREFIX = "B"
EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except ValueError:
        return False


def generate_bill_number() -> str:
    # Combines epoch seconds + random suffix to reduce collision chance
    return f"{BILL_PREFIX}{int(time.time())}{random.randint(100, 999)}"


def format_currency(amount: Any) -> str:
    try:
        return f"{float(amount):.2f}"
    except (TypeError, ValueError):
        return "0.00"


def valid_email(email: str) -> bool:
    return bool(EMAIL_REGEX.match(email))


def now_iso() -> str:
    return datetime.utcnow().isoformat()


if __name__ == "__main__":  # quick smoke tests
    pwd = "secret123"
    h = hash_password(pwd)
    assert verify_password(pwd, h)
    print("Sample bill number:", generate_bill_number())
