"""
Formatting utilities for displaying data in Vietnamese format.
"""

from datetime import datetime


def format_currency(amount: float) -> str:
    """Format number as VND currency."""
    return f"{amount:,.0f} VND"


def format_date(date_str: str | datetime) -> str:
    """Format ISO date to Vietnamese format (dd/mm/yyyy)."""
    if isinstance(date_str, str):
        try:
            dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        except ValueError:
            return date_str
    else:
        dt = date_str

    return dt.strftime("%d/%m/%Y")


def format_datetime(datetime_str: str | datetime) -> str:
    """Format ISO datetime to Vietnamese format (dd/mm/yyyy HH:MM)."""
    if isinstance(datetime_str, str):
        try:
            dt = datetime.fromisoformat(datetime_str.replace("Z", "+00:00"))
        except ValueError:
            return datetime_str
    else:
        dt = datetime_str

    return dt.strftime("%d/%m/%Y %H:%M")


def format_percentage(value: float, decimals: int = 1) -> str:
    """Format as percentage."""
    return f"{value:.{decimals}f}%"


def get_month_name_vietnamese(month: int) -> str:
    """Convert month number to Vietnamese name."""
    months = {
        1: "Tháng Một",
        2: "Tháng Hai",
        3: "Tháng Ba",
        4: "Tháng Tư",
        5: "Tháng Năm",
        6: "Tháng Sáu",
        7: "Tháng Bảy",
        8: "Tháng Tám",
        9: "Tháng Chín",
        10: "Tháng Mười",
        11: "Tháng Mười Một",
        12: "Tháng Mười Hai",
    }
    return months.get(month, f"Tháng {month}")

