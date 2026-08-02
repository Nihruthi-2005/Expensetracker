"""
income.py
---------
Tkinter window(s) for managing Income records: Add, View, Update, Delete,
and Search. A single IncomeWindow class handles all these modes to keep
navigation from the dashboard simple, while internally building the
right layout for each mode.
"""

import tkinter as tk
from tkinter import ttk

from database import Database
from utils import (
    is_empty,
    is_valid_amount,
    is_valid_date,
    today_str,
    show_error,
    show_success,
    ask_yes_no,
    build_treeview,
    clear_treeview,
    format_currency,
)


class IncomeWindow:
    """
    Window for income management.

    mode -> "add"    : shows a form to add a new income record
            "view"    : shows a table of all income with update/delete controls
            "search"  : shows a search box + results table with update/delete controls
    """

    def __init__(self, window, user_id, mode="view", on_change=None):
        self.db = Database()
        self.window = window
        self.user_id = user_id
        self.mode = mode
        self.on_change = on_change  # callback to refresh dashboard balance
        self.selected_income_id = None

        titles = {
            "add": "Add Income",
            "view": "View Income",
            "search": "Search Income",
        }
        self.window.title(f"Personal Expense Tracker - {titles.get(mode, 'Income')}")
        self.window.geometry("650x520")

        if mode == "add":
            self.build_add_form()
        else:
            self.build_table_view(searchable=(mode == "search"))

    # ==================================================================
    # ADD MODE
    # ==================================================================
    def build_add_form(self):
        """Build the form used to add a new income record."""
        ttk.Label(self.window, text="Add Income", font=("Segoe UI", 15, "bold")).pack(pady=15)

        form = ttk.Frame(self.window)
        form.pack(pady=10)

        ttk.Label(form, text="Source:").grid(row=0, column=0, sticky="w", padx=10, pady=10)
        self.source_entry = ttk.Entry(form, width=30)
        self.source_entry.grid(row=0, column=1, padx=10, pady=10)

        ttk.Label(form, text="Amount:").grid(row=1, column=0, sticky="w", padx=10, pady=10)
        self.amount_entry = ttk.Entry(form, width=30)
        self.amount_entry.grid(row=1, column=1, padx=10, pady=10)

        ttk.Label(form, text="Date (YYYY-MM-DD):").grid(row=2, column=0, sticky="w", padx=10, pady=10)
        self.date_entry = ttk.Entry(form, width=30)
        self.date_entry.insert(0, today_str())
        self.date_entry.grid(row=2, column=1, padx=10, pady=10)

        save_btn = ttk.Button(self.window, text="Save Income", command=self.handle_add)
        save_btn.pack(pady=15, ipadx=10)

    def handle_add(self):
        """Validate and insert a new income record."""
        source = self.source_entry.get().strip()
        amount = self.amount_entry.get().strip()
        date = self.date_entry.get().strip()

        if is_empty(source):
            show_error("Invalid Input", "Source cannot be empty.")
            return
        if not is_valid_amount(amount):
            show_error("Invalid Input", "Amount must be a positive number.")
            return
        if not is_valid_date(date):
            show_error("Invalid Input", "Date must be in YYYY-MM-DD format.")
            return

        self.db.add_income(self.user_id, source, float(amount), date)
        show_success("Success", "Income record added successfully.")

        # Clear form for the next entry
        self.source_entry.delete(0, tk.END)
        self.amount_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, today_str())

        if self.on_change:
            self.on_change()

    # ==================================================================
    # VIEW / SEARCH MODE (shared table + update/delete controls)
    # ==================================================================
    def build_table_view(self, searchable=False):
        """Build the table view used for both 'view' and 'search' modes."""
        heading_text = "Search Income" if searchable else "All Income Records"
        ttk.Label(self.window, text=heading_text, font=("Segoe UI", 15, "bold")).pack(pady=10)

        if searchable:
            search_frame = ttk.Frame(self.window)
            search_frame.pack(pady=5)

            ttk.Label(search_frame, text="Search by source:").pack(side="left", padx=5)
            self.search_entry = ttk.Entry(search_frame, width=25)
            self.search_entry.pack(side="left", padx=5)
            self.search_entry.bind("<Return>", lambda e: self.handle_search())

            ttk.Button(search_frame, text="Search", command=self.handle_search).pack(side="left", padx=5)
            ttk.Button(search_frame, text="Clear", command=self.load_all_income).pack(side="left", padx=5)

        # --- Table ---
        table_frame = ttk.Frame(self.window)
        table_frame.pack(fill="both", expand=True, padx=15, pady=10)

        columns = ("id", "source", "amount", "date")
        headings = ("ID", "Source", "Amount", "Date")
        widths = (50, 220, 120, 120)
        self.tree = build_treeview(table_frame, columns, headings, widths)
        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self.handle_row_select)

        # --- Update / Delete form (populated when a row is selected) ---
        edit_frame = ttk.LabelFrame(self.window, text="Update Selected Record")
        edit_frame.pack(fill="x", padx=15, pady=10)

        ttk.Label(edit_frame, text="Source:").grid(row=0, column=0, padx=8, pady=8, sticky="w")
        self.edit_source = ttk.Entry(edit_frame, width=20)
        self.edit_source.grid(row=0, column=1, padx=8, pady=8)

        ttk.Label(edit_frame, text="Amount:").grid(row=0, column=2, padx=8, pady=8, sticky="w")
        self.edit_amount = ttk.Entry(edit_frame, width=12)
        self.edit_amount.grid(row=0, column=3, padx=8, pady=8)

        ttk.Label(edit_frame, text="Date:").grid(row=0, column=4, padx=8, pady=8, sticky="w")
        self.edit_date = ttk.Entry(edit_frame, width=14)
        self.edit_date.grid(row=0, column=5, padx=8, pady=8)

        btn_frame = ttk.Frame(self.window)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="Update", command=self.handle_update).grid(row=0, column=0, padx=8)
        ttk.Button(btn_frame, text="Delete", command=self.handle_delete).grid(row=0, column=1, padx=8)

        # Load initial data
        self.load_all_income()

    def load_all_income(self):
        """Populate the table with all income records for the current user."""
        if hasattr(self, "search_entry"):
            self.search_entry.delete(0, tk.END)
        rows = self.db.get_income(self.user_id)
        self._populate_table(rows)

    def handle_search(self):
        """Search income records by keyword and populate the table."""
        keyword = self.search_entry.get().strip()
        if is_empty(keyword):
            self.load_all_income()
            return
        rows = self.db.search_income(self.user_id, keyword)
        self._populate_table(rows)
        if not rows:
            show_error("No Results", f"No income records found matching '{keyword}'.")

    def _populate_table(self, rows):
        """Clear and refill the Treeview with the given rows."""
        clear_treeview(self.tree)
        for income_id, source, amount, date in rows:
            self.tree.insert(
                "", "end", iid=str(income_id),
                values=(income_id, source, format_currency(amount), date)
            )
        self.selected_income_id = None
        self._clear_edit_fields()

    def handle_row_select(self, event):
        """When a table row is clicked, load its values into the edit form."""
        selection = self.tree.selection()
        if not selection:
            return
        item = self.tree.item(selection[0])
        income_id, source, amount_display, date = item["values"]

        self.selected_income_id = income_id
        self.edit_source.delete(0, tk.END)
        self.edit_source.insert(0, source)

        self.edit_amount.delete(0, tk.END)
        # Strip the $ and commas back out for editing
        raw_amount = str(amount_display).replace("₹", "").replace(",", "")
        self.edit_amount.insert(0, raw_amount)

        self.edit_date.delete(0, tk.END)
        self.edit_date.insert(0, date)

    def _clear_edit_fields(self):
        for entry in (self.edit_source, self.edit_amount, self.edit_date):
            entry.delete(0, tk.END)

    def handle_update(self):
        """Validate and update the selected income record."""
        if self.selected_income_id is None:
            show_error("No Selection", "Please select a record from the table to update.")
            return

        source = self.edit_source.get().strip()
        amount = self.edit_amount.get().strip()
        date = self.edit_date.get().strip()

        if is_empty(source):
            show_error("Invalid Input", "Source cannot be empty.")
            return
        if not is_valid_amount(amount):
            show_error("Invalid Input", "Amount must be a positive number.")
            return
        if not is_valid_date(date):
            show_error("Invalid Input", "Date must be in YYYY-MM-DD format.")
            return

        self.db.update_income(self.selected_income_id, source, float(amount), date)
        show_success("Success", "Income record updated successfully.")
        self.load_all_income()
        if self.on_change:
            self.on_change()

    def handle_delete(self):
        """Delete the selected income record after confirmation."""
        if self.selected_income_id is None:
            show_error("No Selection", "Please select a record from the table to delete.")
            return

        confirmed = ask_yes_no("Confirm Delete", "Are you sure you want to delete this income record?")
        if not confirmed:
            return

        self.db.delete_income(self.selected_income_id)
        show_success("Deleted", "Income record deleted successfully.")
        self.load_all_income()
        if self.on_change:
            self.on_change()
