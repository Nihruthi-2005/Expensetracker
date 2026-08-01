"""
reports.py
----------
Tkinter window for viewing Monthly Income Summary, Monthly Expense Summary,
and the overall Balance (Income - Expense) for a selected month/year.
"""

import tkinter as tk
from tkinter import ttk

from database import Database
from utils import (
    show_error,
    build_treeview,
    clear_treeview,
    format_currency,
    current_year_month,
)

MONTH_NAMES = [
    "01 - January", "02 - February", "03 - March", "04 - April",
    "05 - May", "06 - June", "07 - July", "08 - August",
    "09 - September", "10 - October", "11 - November", "12 - December",
]


class ReportsWindow:
    """Window for generating monthly income/expense/balance summaries."""

    def __init__(self, window, user_id):
        self.db = Database()
        self.window = window
        self.user_id = user_id

        self.window.title("Personal Expense Tracker - Monthly Reports")
        self.window.geometry("600x520")

        self.build_widgets()

    def build_widgets(self):
        """Create and lay out the report selection controls and results area."""
        ttk.Label(
            self.window, text="Monthly Summary Report", font=("Segoe UI", 15, "bold")
        ).pack(pady=15)

        current_year, current_month = current_year_month()

        selector_frame = ttk.Frame(self.window)
        selector_frame.pack(pady=10)

        ttk.Label(selector_frame, text="Year:").grid(row=0, column=0, padx=8, pady=5)
        self.year_entry = ttk.Entry(selector_frame, width=8)
        self.year_entry.insert(0, current_year)
        self.year_entry.grid(row=0, column=1, padx=8, pady=5)

        ttk.Label(selector_frame, text="Month:").grid(row=0, column=2, padx=8, pady=5)
        self.month_combo = ttk.Combobox(selector_frame, values=MONTH_NAMES, width=15, state="readonly")
        # Pre-select the current month in the dropdown
        self.month_combo.current(int(current_month) - 1)
        self.month_combo.grid(row=0, column=3, padx=8, pady=5)

        generate_btn = ttk.Button(selector_frame, text="Generate Report", command=self.generate_report)
        generate_btn.grid(row=0, column=4, padx=12, pady=5)

        # --- Summary cards ---
        summary_frame = ttk.Frame(self.window)
        summary_frame.pack(pady=15)

        self.income_value = self._build_summary_card(summary_frame, "Monthly Income", 0)
        self.expense_value = self._build_summary_card(summary_frame, "Monthly Expenses", 1)
        self.balance_value = self._build_summary_card(summary_frame, "Monthly Balance", 2)

        # --- Category breakdown table ---
        ttk.Label(
            self.window, text="Expense Breakdown by Category", font=("Segoe UI", 11, "bold")
        ).pack(pady=(10, 5))

        table_frame = ttk.Frame(self.window)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)

        columns = ("category", "total")
        headings = ("Category", "Total Spent")
        widths = (250, 150)
        self.tree = build_treeview(table_frame, columns, headings, widths)
        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        # Generate an initial report for the current month on open
        self.generate_report()

    def _build_summary_card(self, parent, label_text, column):
        """Build one summary 'card' (label + value) and return the value Label widget."""
        card = ttk.Frame(parent, relief="groove", padding=10)
        card.grid(row=0, column=column, padx=10)

        ttk.Label(card, text=label_text, font=("Segoe UI", 9)).pack()
        value_label = ttk.Label(card, text="$0.00", font=("Segoe UI", 13, "bold"))
        value_label.pack(pady=(5, 0))
        return value_label

    def generate_report(self):
        """Validate the selected year/month and populate the summary + table."""
        year = self.year_entry.get().strip()
        month_selection = self.month_combo.get()

        if not year.isdigit() or len(year) != 4:
            show_error("Invalid Input", "Please enter a valid 4-digit year, e.g. 2026.")
            return
        if not month_selection:
            show_error("Invalid Input", "Please select a month.")
            return

        month = month_selection.split(" - ")[0]  # e.g. "07 - July" -> "07"

        income_total = self.db.monthly_income_summary(self.user_id, year, month)
        expense_total = self.db.monthly_expense_summary(self.user_id, year, month)
        balance = income_total - expense_total

        self.income_value.config(text=format_currency(income_total))
        self.expense_value.config(text=format_currency(expense_total))
        self.balance_value.config(text=format_currency(balance))

        color = "#B00020" if balance < 0 else "#1B7A1B"
        self.balance_value.config(foreground=color)

        # Populate category breakdown
        clear_treeview(self.tree)
        breakdown = self.db.expense_summary_by_category(self.user_id, year, month)
        for category, total in breakdown:
            self.tree.insert("", "end", values=(category, format_currency(total)))
