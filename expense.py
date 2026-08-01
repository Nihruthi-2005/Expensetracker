"""
expense.py
----------
Tkinter window(s) for managing Expense records: Add, View, Update, Delete,
and Search. Mirrors the structure of income.py but includes the extra
'category' and 'description' fields specific to expenses.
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

# A simple preset list of common categories to speed up data entry.
EXPENSE_CATEGORIES = [
    "Food", "Transport", "Housing", "Utilities", "Entertainment",
    "Healthcare", "Shopping", "Education", "Other",
]


class ExpenseWindow:
    """
    Window for expense management.

    mode -> "add"    : shows a form to add a new expense record
            "view"    : shows a table of all expenses with update/delete controls
            "search"  : shows a search box + results table with update/delete controls
    """

    def __init__(self, window, user_id, mode="view", on_change=None):
        self.db = Database()
        self.window = window
        self.user_id = user_id
        self.mode = mode
        self.on_change = on_change
        self.selected_expense_id = None

        titles = {
            "add": "Add Expense",
            "view": "View Expenses",
            "search": "Search Expenses",
        }
        self.window.title(f"Personal Expense Tracker - {titles.get(mode, 'Expenses')}")
        self.window.geometry("720x560")

        if mode == "add":
            self.build_add_form()
        else:
            self.build_table_view(searchable=(mode == "search"))

    # ==================================================================
    # ADD MODE
    # ==================================================================
    def build_add_form(self):
        """Build the form used to add a new expense record."""
        ttk.Label(self.window, text="Add Expense", font=("Segoe UI", 15, "bold")).pack(pady=15)

        form = ttk.Frame(self.window)
        form.pack(pady=10)

        ttk.Label(form, text="Category:").grid(row=0, column=0, sticky="w", padx=10, pady=10)
        self.category_combo = ttk.Combobox(form, values=EXPENSE_CATEGORIES, width=27, state="normal")
        self.category_combo.grid(row=0, column=1, padx=10, pady=10)

        ttk.Label(form, text="Amount:").grid(row=1, column=0, sticky="w", padx=10, pady=10)
        self.amount_entry = ttk.Entry(form, width=30)
        self.amount_entry.grid(row=1, column=1, padx=10, pady=10)

        ttk.Label(form, text="Description:").grid(row=2, column=0, sticky="w", padx=10, pady=10)
        self.description_entry = ttk.Entry(form, width=30)
        self.description_entry.grid(row=2, column=1, padx=10, pady=10)

        ttk.Label(form, text="Date (YYYY-MM-DD):").grid(row=3, column=0, sticky="w", padx=10, pady=10)
        self.date_entry = ttk.Entry(form, width=30)
        self.date_entry.insert(0, today_str())
        self.date_entry.grid(row=3, column=1, padx=10, pady=10)

        save_btn = ttk.Button(self.window, text="Save Expense", command=self.handle_add)
        save_btn.pack(pady=15, ipadx=10)

    def handle_add(self):
        """Validate and insert a new expense record."""
        category = self.category_combo.get().strip()
        amount = self.amount_entry.get().strip()
        description = self.description_entry.get().strip()
        date = self.date_entry.get().strip()

        if is_empty(category):
            show_error("Invalid Input", "Category cannot be empty.")
            return
        if not is_valid_amount(amount):
            show_error("Invalid Input", "Amount must be a positive number.")
            return
        if not is_valid_date(date):
            show_error("Invalid Input", "Date must be in YYYY-MM-DD format.")
            return

        self.db.add_expense(self.user_id, category, float(amount), description, date)
        show_success("Success", "Expense record added successfully.")

        # Clear form for next entry
        self.category_combo.set("")
        self.amount_entry.delete(0, tk.END)
        self.description_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, today_str())

        if self.on_change:
            self.on_change()

    # ==================================================================
    # VIEW / SEARCH MODE (shared table + update/delete controls)
    # ==================================================================
    def build_table_view(self, searchable=False):
        """Build the table view used for both 'view' and 'search' modes."""
        heading_text = "Search Expenses" if searchable else "All Expense Records"
        ttk.Label(self.window, text=heading_text, font=("Segoe UI", 15, "bold")).pack(pady=10)

        if searchable:
            search_frame = ttk.Frame(self.window)
            search_frame.pack(pady=5)

            ttk.Label(search_frame, text="Search by category/description:").pack(side="left", padx=5)
            self.search_entry = ttk.Entry(search_frame, width=25)
            self.search_entry.pack(side="left", padx=5)
            self.search_entry.bind("<Return>", lambda e: self.handle_search())

            ttk.Button(search_frame, text="Search", command=self.handle_search).pack(side="left", padx=5)
            ttk.Button(search_frame, text="Clear", command=self.load_all_expenses).pack(side="left", padx=5)

        # --- Table ---
        table_frame = ttk.Frame(self.window)
        table_frame.pack(fill="both", expand=True, padx=15, pady=10)

        columns = ("id", "category", "amount", "description", "date")
        headings = ("ID", "Category", "Amount", "Description", "Date")
        widths = (40, 110, 100, 220, 110)
        self.tree = build_treeview(table_frame, columns, headings, widths)
        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self.handle_row_select)

        # --- Update / Delete form ---
        edit_frame = ttk.LabelFrame(self.window, text="Update Selected Record")
        edit_frame.pack(fill="x", padx=15, pady=10)

        ttk.Label(edit_frame, text="Category:").grid(row=0, column=0, padx=6, pady=8, sticky="w")
        self.edit_category = ttk.Combobox(edit_frame, values=EXPENSE_CATEGORIES, width=14)
        self.edit_category.grid(row=0, column=1, padx=6, pady=8)

        ttk.Label(edit_frame, text="Amount:").grid(row=0, column=2, padx=6, pady=8, sticky="w")
        self.edit_amount = ttk.Entry(edit_frame, width=10)
        self.edit_amount.grid(row=0, column=3, padx=6, pady=8)

        ttk.Label(edit_frame, text="Description:").grid(row=0, column=4, padx=6, pady=8, sticky="w")
        self.edit_description = ttk.Entry(edit_frame, width=18)
        self.edit_description.grid(row=0, column=5, padx=6, pady=8)

        ttk.Label(edit_frame, text="Date:").grid(row=0, column=6, padx=6, pady=8, sticky="w")
        self.edit_date = ttk.Entry(edit_frame, width=12)
        self.edit_date.grid(row=0, column=7, padx=6, pady=8)

        btn_frame = ttk.Frame(self.window)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="Update", command=self.handle_update).grid(row=0, column=0, padx=8)
        ttk.Button(btn_frame, text="Delete", command=self.handle_delete).grid(row=0, column=1, padx=8)

        self.load_all_expenses()

    def load_all_expenses(self):
        """Populate the table with all expense records for the current user."""
        if hasattr(self, "search_entry"):
            self.search_entry.delete(0, tk.END)
        rows = self.db.get_expenses(self.user_id)
        self._populate_table(rows)

    def handle_search(self):
        """Search expense records by keyword and populate the table."""
        keyword = self.search_entry.get().strip()
        if is_empty(keyword):
            self.load_all_expenses()
            return
        rows = self.db.search_expenses(self.user_id, keyword)
        self._populate_table(rows)
        if not rows:
            show_error("No Results", f"No expense records found matching '{keyword}'.")

    def _populate_table(self, rows):
        """Clear and refill the Treeview with the given rows."""
        clear_treeview(self.tree)
        for expense_id, category, amount, description, date in rows:
            self.tree.insert(
                "", "end", iid=str(expense_id),
                values=(expense_id, category, format_currency(amount), description or "", date)
            )
        self.selected_expense_id = None
        self._clear_edit_fields()

    def handle_row_select(self, event):
        """When a table row is clicked, load its values into the edit form."""
        selection = self.tree.selection()
        if not selection:
            return
        item = self.tree.item(selection[0])
        expense_id, category, amount_display, description, date = item["values"]

        self.selected_expense_id = expense_id
        self.edit_category.set(category)

        self.edit_amount.delete(0, tk.END)
        raw_amount = str(amount_display).replace("$", "").replace(",", "")
        self.edit_amount.insert(0, raw_amount)

        self.edit_description.delete(0, tk.END)
        self.edit_description.insert(0, description)

        self.edit_date.delete(0, tk.END)
        self.edit_date.insert(0, date)

    def _clear_edit_fields(self):
        self.edit_category.set("")
        for entry in (self.edit_amount, self.edit_description, self.edit_date):
            entry.delete(0, tk.END)

    def handle_update(self):
        """Validate and update the selected expense record."""
        if self.selected_expense_id is None:
            show_error("No Selection", "Please select a record from the table to update.")
            return

        category = self.edit_category.get().strip()
        amount = self.edit_amount.get().strip()
        description = self.edit_description.get().strip()
        date = self.edit_date.get().strip()

        if is_empty(category):
            show_error("Invalid Input", "Category cannot be empty.")
            return
        if not is_valid_amount(amount):
            show_error("Invalid Input", "Amount must be a positive number.")
            return
        if not is_valid_date(date):
            show_error("Invalid Input", "Date must be in YYYY-MM-DD format.")
            return

        self.db.update_expense(self.selected_expense_id, category, float(amount), description, date)
        show_success("Success", "Expense record updated successfully.")
        self.load_all_expenses()
        if self.on_change:
            self.on_change()

    def handle_delete(self):
        """Delete the selected expense record after confirmation."""
        if self.selected_expense_id is None:
            show_error("No Selection", "Please select a record from the table to delete.")
            return

        confirmed = ask_yes_no("Confirm Delete", "Are you sure you want to delete this expense record?")
        if not confirmed:
            return

        self.db.delete_expense(self.selected_expense_id)
        show_success("Deleted", "Expense record deleted successfully.")
        self.load_all_expenses()
        if self.on_change:
            self.on_change()
