"""
utils.py
--------
Shared helper functions used across the Personal Expense Tracker GUI.
Centralizing validation and small reusable widgets here keeps
login.py, register.py, income.py, and expense.py free of duplicate code.
"""

import re
from datetime import datetime
from tkinter import messagebox, ttk


# ----------------------------------------------------------------------
# Validation helpers
# ----------------------------------------------------------------------
def is_empty(value):
    """Return True if a string is empty or only whitespace."""
    return value is None or value.strip() == ""


def is_valid_amount(value):
    """
    Return True if value can be parsed as a positive float.
    Used for validating income/expense amount fields.
    """
    try:
        amount = float(value)
        return amount > 0
    except (ValueError, TypeError):
        return False


def is_valid_date(value):
    """Return True if value matches the YYYY-MM-DD date format and is a real date."""
    if is_empty(value):
        return False
    try:
        datetime.strptime(value.strip(), "%Y-%m-%d")
        return True
    except ValueError:
        return False


def is_valid_username(value):
    """
    Username rules: 3-20 characters, letters/numbers/underscores only.
    Keeps things simple and beginner-friendly while avoiding blank/odd input.
    """
    if is_empty(value):
        return False
    return re.match(r"^[A-Za-z0-9_]{3,20}$", value.strip()) is not None


def is_valid_password(value):
    """Password rule: at least 4 characters (kept simple for a learning project)."""
    return not is_empty(value) and len(value.strip()) >= 4


def today_str():
    """Return today's date as a YYYY-MM-DD string, used as a sensible default."""
    return datetime.now().strftime("%Y-%m-%d")


def current_year_month():
    """Return the current (year, month) as zero-padded strings, e.g. ('2026', '07')."""
    now = datetime.now()
    return now.strftime("%Y"), now.strftime("%m")


# ----------------------------------------------------------------------
# Message box shortcuts
# ----------------------------------------------------------------------
def show_error(title, message):
    """Display a standardized error message box."""
    messagebox.showerror(title, message)


def show_success(title, message):
    """Display a standardized success/info message box."""
    messagebox.showinfo(title, message)


def show_warning(title, message):
    """Display a standardized warning message box."""
    messagebox.showwarning(title, message)


def ask_yes_no(title, message):
    """Display a confirmation dialog and return True/False."""
    return messagebox.askyesno(title, message)


# ----------------------------------------------------------------------
# Reusable Treeview builder
# ----------------------------------------------------------------------
def build_treeview(parent, columns, headings, widths=None):
    """
    Create and return a configured ttk.Treeview widget.

    columns  -> list of internal column keys, e.g. ['id', 'source', 'amount']
    headings -> list of display headings, same order as columns
    widths   -> optional list of pixel widths per column
    """
    tree = ttk.Treeview(parent, columns=columns, show="headings")
    for i, col in enumerate(columns):
        tree.heading(col, text=headings[i])
        width = widths[i] if widths else 120
        tree.column(col, width=width, anchor="center")
    return tree


def clear_treeview(tree):
    """Remove all rows from a Treeview widget."""
    for item in tree.get_children():
        tree.delete(item)


def format_currency(amount):
    """Format a number as a currency string, e.g. 1234.5 -> '$1,234.50'."""
    try:
        return f"${float(amount):,.2f}"
    except (ValueError, TypeError):
        return "$0.00"
