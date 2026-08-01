"""
dashboard.py
------------
The Home Dashboard shown after a successful login. Displays a quick
balance summary (total income, total expenses, net balance) and provides
navigation buttons to every feature of the application.
"""

import tkinter as tk
from tkinter import ttk

from database import Database
from utils import format_currency


class Dashboard:
    """Main hub window with navigation to Income, Expense, and Reports screens."""

    def __init__(self, window, login_root, user_id, username):
        """
        window     -> the Toplevel window this dashboard renders into
        login_root -> reference to the hidden root/login window (restored on logout)
        user_id    -> the logged-in user's id
        username   -> the logged-in user's username (for display)
        """
        self.db = Database()
        self.window = window
        self.login_root = login_root
        self.user_id = user_id
        self.username = username

        self.window.title("Personal Expense Tracker - Dashboard")
        self.window.geometry("560x520")
        self.window.resizable(False, False)

        # Ensure logging out / closing properly returns to the login screen
        self.window.protocol("WM_DELETE_WINDOW", self.handle_logout)

        self.build_widgets()
        self.refresh_summary()

    def build_widgets(self):
        """Create and lay out the dashboard's labels and buttons."""
        header_frame = ttk.Frame(self.window)
        header_frame.pack(fill="x", pady=(20, 10))

        welcome_label = ttk.Label(
            header_frame, text=f"Welcome, {self.username}!", font=("Segoe UI", 16, "bold")
        )
        welcome_label.pack()

        subtitle_label = ttk.Label(
            header_frame, text="Here is your financial overview", font=("Segoe UI", 10)
        )
        subtitle_label.pack(pady=(2, 0))

        # --- Balance summary cards ---
        summary_frame = ttk.Frame(self.window)
        summary_frame.pack(pady=15)

        self.income_value = self._build_summary_card(summary_frame, "Total Income", 0)
        self.expense_value = self._build_summary_card(summary_frame, "Total Expenses", 1)
        self.balance_value = self._build_summary_card(summary_frame, "Balance", 2)

        # --- Navigation buttons ---
        nav_frame = ttk.Frame(self.window)
        nav_frame.pack(pady=20)

        buttons = [
            ("Add Income", self.open_add_income),
            ("Add Expense", self.open_add_expense),
            ("View Income", self.open_view_income),
            ("View Expenses", self.open_view_expenses),
            ("Search Income", self.open_search_income),
            ("Search Expenses", self.open_search_expenses),
            ("Monthly Reports", self.open_reports),
            ("Refresh Balance", self.refresh_summary),
        ]

        for i, (text, command) in enumerate(buttons):
            row, col = divmod(i, 2)
            btn = ttk.Button(nav_frame, text=text, command=command, width=22)
            btn.grid(row=row, column=col, padx=10, pady=8)

        # --- Logout / Exit ---
        footer_frame = ttk.Frame(self.window)
        footer_frame.pack(pady=15)

        logout_btn = ttk.Button(footer_frame, text="Logout", command=self.handle_logout)
        logout_btn.grid(row=0, column=0, padx=10)

        exit_btn = ttk.Button(footer_frame, text="Exit Application", command=self.handle_exit)
        exit_btn.grid(row=0, column=1, padx=10)

    def _build_summary_card(self, parent, label_text, column):
        """Build one summary 'card' (label + value) and return the value Label widget."""
        card = ttk.Frame(parent, relief="groove", padding=10)
        card.grid(row=0, column=column, padx=8)

        ttk.Label(card, text=label_text, font=("Segoe UI", 9)).pack()
        value_label = ttk.Label(card, text="$0.00", font=("Segoe UI", 13, "bold"))
        value_label.pack(pady=(5, 0))
        return value_label

    def refresh_summary(self):
        """Recalculate and redisplay the income/expense/balance summary."""
        income_total, expense_total, balance = self.db.calculate_balance(self.user_id)
        self.income_value.config(text=format_currency(income_total))
        self.expense_value.config(text=format_currency(expense_total))
        self.balance_value.config(text=format_currency(balance))

        # Color the balance red if negative, green if positive
        color = "#B00020" if balance < 0 else "#1B7A1B"
        self.balance_value.config(foreground=color)

    # ------------------------------------------------------------------
    # Navigation handlers - each opens a Toplevel window for that feature
    # ------------------------------------------------------------------
    def open_add_income(self):
        from income import IncomeWindow
        IncomeWindow(tk.Toplevel(self.window), self.user_id, mode="add", on_change=self.refresh_summary)

    def open_view_income(self):
        from income import IncomeWindow
        IncomeWindow(tk.Toplevel(self.window), self.user_id, mode="view", on_change=self.refresh_summary)

    def open_search_income(self):
        from income import IncomeWindow
        IncomeWindow(tk.Toplevel(self.window), self.user_id, mode="search", on_change=self.refresh_summary)

    def open_add_expense(self):
        from expense import ExpenseWindow
        ExpenseWindow(tk.Toplevel(self.window), self.user_id, mode="add", on_change=self.refresh_summary)

    def open_view_expenses(self):
        from expense import ExpenseWindow
        ExpenseWindow(tk.Toplevel(self.window), self.user_id, mode="view", on_change=self.refresh_summary)

    def open_search_expenses(self):
        from expense import ExpenseWindow
        ExpenseWindow(tk.Toplevel(self.window), self.user_id, mode="search", on_change=self.refresh_summary)

    def open_reports(self):
        from reports import ReportsWindow
        ReportsWindow(tk.Toplevel(self.window), self.user_id)

    # ------------------------------------------------------------------
    # Logout / Exit
    # ------------------------------------------------------------------
    def handle_logout(self):
        """Close the dashboard and bring back the login window."""
        self.window.destroy()
        self.login_root.deiconify()

    def handle_exit(self):
        """Close the entire application."""
        self.login_root.destroy()
