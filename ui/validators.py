"""Form validation. Each validator returns (clean_value, error_message_or_None)."""
import re
from decimal import Decimal, InvalidOperation


def required(value: str, label: str, max_len: int = 100):
    value = (value or "").strip()
    if not value:
        return value, f"{label} is required."
    if len(value) > max_len:
        return value, f"{label} must be {max_len} characters or fewer."
    if "%" in value or "\\" in value:
        return value, f"{label} can't contain % or \\ characters."
    return value, None


def phone(value: str):
    cleaned = re.sub(r"[\s-]", "", value or "")
    if not re.fullmatch(r"\+?\d{7,14}", cleaned):
        return cleaned, "Enter a valid phone number (7-14 digits, optional leading +)."
    return cleaned, None


def money(value: str, label: str = "Amount"):
    try:
        number = Decimal((value or "").strip().replace(",", ""))
    except InvalidOperation:
        return None, f"{label} must be a number, e.g. 499.00."
    if number < 0 or number >= Decimal("100000000"):
        return None, f"{label} must be between 0 and 99,999,999.99."
    return number.quantize(Decimal("0.01")), None


def whole(value: str, label: str = "Quantity"):
    text = (value or "").strip()
    if not re.fullmatch(r"\d{1,9}", text):
        return None, f"{label} must be a whole number (0 or more)."
    return int(text), None


def sql_quote(value: str) -> str:
    """The existing update_* methods build SQL with f-strings; doubling quotes keeps names like O'Brien working."""
    return value.replace("'", "''")
