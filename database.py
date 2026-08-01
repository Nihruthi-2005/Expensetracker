"""
database.py
------------
Handles all database connectivity and operations for the Personal Expense
Tracker application. This module is the single source of truth for SQLite
access — every other module (login, register, income, expense, reports)
goes through the Database class defined here instead of touching sqlite3
directly. Keeping all SQL in one place makes the project easier to test,
debug, and extend.

Tables:
    Users     -> user_id, username, password
    Income    -> income_id, user_id, source, amount, date
    Expenses  -> expense_id, user_id, category, amount, description, date
"""

import sqlite3
import os

# Name of the SQLite database file. It lives in the same folder as this
# script so the app works regardless of the current working directory.
DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expense.db")


class Database:
    """
    A thin data-access layer around sqlite3.

    Every public method opens its own short-lived connection, performs one
    unit of work, commits (if needed), and closes the connection. This
    keeps the class simple and avoids leaving connections open across the
    lifetime of the Tkinter GUI.
    """

    def __init__(self, db_name=DB_NAME):
        self.db_name = db_name
        self.create_tables()

    # ------------------------------------------------------------------
    # Connection helper
    # ------------------------------------------------------------------
    def get_connection(self):
        """Return a new sqlite3 connection with foreign keys enforced."""
        conn = sqlite3.connect(self.db_name)
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    # ------------------------------------------------------------------
    # Table creation
    # ------------------------------------------------------------------
    def create_tables(self):
        """Create the Users, Income, and Expenses tables if they don't exist."""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Users table: stores login credentials.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL
            )
        """)

        # Income table: each row belongs to a single user.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Income (
                income_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                source TEXT NOT NULL,
                amount REAL NOT NULL,
                date TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE
            )
        """)

        # Expenses table: each row belongs to a single user.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Expenses (
                expense_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                description TEXT,
                date TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE
            )
        """)

        conn.commit()
        conn.close()

    # ==================================================================
    # USER OPERATIONS
    # ==================================================================
    def username_exists(self, username):
        """Return True if the given username is already registered."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM Users WHERE username = ?", (username,))
        result = cursor.fetchone()
        conn.close()
        return result is not None

    def create_user(self, username, password):
        """
        Insert a new user record.
        Returns True on success, False if the username is already taken.
        """
        if self.username_exists(username):
            return False

        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO Users (username, password) VALUES (?, ?)",
            (username, password)
        )
        conn.commit()
        conn.close()
        return True

    def validate_login(self, username, password):
        """
        Check a username/password pair against the Users table.
        Returns the user_id if valid, otherwise None.
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT user_id FROM Users WHERE username = ? AND password = ?",
            (username, password)
        )
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None

    # ==================================================================
    # INCOME OPERATIONS (Create, Read, Update, Delete)
    # ==================================================================
    def add_income(self, user_id, source, amount, date):
        """Insert a new income record for the given user."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO Income (user_id, source, amount, date) VALUES (?, ?, ?, ?)",
            (user_id, source, amount, date)
        )
        conn.commit()
        conn.close()

    def get_income(self, user_id):
        """Return all income records for the given user, most recent first."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT income_id, source, amount, date FROM Income "
            "WHERE user_id = ? ORDER BY date DESC, income_id DESC",
            (user_id,)
        )
        rows = cursor.fetchall()
        conn.close()
        return rows

    def update_income(self, income_id, source, amount, date):
        """Update an existing income record by its income_id."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE Income SET source = ?, amount = ?, date = ? WHERE income_id = ?",
            (source, amount, date, income_id)
        )
        conn.commit()
        conn.close()

    def delete_income(self, income_id):
        """Delete an income record by its income_id."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Income WHERE income_id = ?", (income_id,))
        conn.commit()
        conn.close()

    def search_income(self, user_id, keyword):
        """Search a user's income records by source (case-insensitive)."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT income_id, source, amount, date FROM Income "
            "WHERE user_id = ? AND source LIKE ? ORDER BY date DESC",
            (user_id, f"%{keyword}%")
        )
        rows = cursor.fetchall()
        conn.close()
        return rows

    def monthly_income_summary(self, user_id, year, month):
        """
        Return the total income for a given user in a given year/month.
        year and month are expected as strings, e.g. year='2026', month='07'.
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT IFNULL(SUM(amount), 0) FROM Income "
            "WHERE user_id = ? AND strftime('%Y', date) = ? AND strftime('%m', date) = ?",
            (user_id, year, month)
        )
        total = cursor.fetchone()[0]
        conn.close()
        return total

    def total_income(self, user_id):
        """Return the all-time total income for a user (used for balance)."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT IFNULL(SUM(amount), 0) FROM Income WHERE user_id = ?",
            (user_id,)
        )
        total = cursor.fetchone()[0]
        conn.close()
        return total

    # ==================================================================
    # EXPENSE OPERATIONS (Create, Read, Update, Delete)
    # ==================================================================
    def add_expense(self, user_id, category, amount, description, date):
        """Insert a new expense record for the given user."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO Expenses (user_id, category, amount, description, date) "
            "VALUES (?, ?, ?, ?, ?)",
            (user_id, category, amount, description, date)
        )
        conn.commit()
        conn.close()

    def get_expenses(self, user_id):
        """Return all expense records for the given user, most recent first."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT expense_id, category, amount, description, date FROM Expenses "
            "WHERE user_id = ? ORDER BY date DESC, expense_id DESC",
            (user_id,)
        )
        rows = cursor.fetchall()
        conn.close()
        return rows

    def update_expense(self, expense_id, category, amount, description, date):
        """Update an existing expense record by its expense_id."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE Expenses SET category = ?, amount = ?, description = ?, date = ? "
            "WHERE expense_id = ?",
            (category, amount, description, date, expense_id)
        )
        conn.commit()
        conn.close()

    def delete_expense(self, expense_id):
        """Delete an expense record by its expense_id."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Expenses WHERE expense_id = ?", (expense_id,))
        conn.commit()
        conn.close()

    def search_expenses(self, user_id, keyword):
        """Search a user's expenses by category or description (case-insensitive)."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT expense_id, category, amount, description, date FROM Expenses "
            "WHERE user_id = ? AND (category LIKE ? OR description LIKE ?) "
            "ORDER BY date DESC",
            (user_id, f"%{keyword}%", f"%{keyword}%")
        )
        rows = cursor.fetchall()
        conn.close()
        return rows

    def monthly_expense_summary(self, user_id, year, month):
        """
        Return the total expenses for a given user in a given year/month.
        year and month are expected as strings, e.g. year='2026', month='07'.
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT IFNULL(SUM(amount), 0) FROM Expenses "
            "WHERE user_id = ? AND strftime('%Y', date) = ? AND strftime('%m', date) = ?",
            (user_id, year, month)
        )
        total = cursor.fetchone()[0]
        conn.close()
        return total

    def expense_summary_by_category(self, user_id, year, month):
        """Return (category, total) rows for a user's expenses in a given month."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT category, IFNULL(SUM(amount), 0) FROM Expenses "
            "WHERE user_id = ? AND strftime('%Y', date) = ? AND strftime('%m', date) = ? "
            "GROUP BY category ORDER BY 2 DESC",
            (user_id, year, month)
        )
        rows = cursor.fetchall()
        conn.close()
        return rows

    def total_expenses(self, user_id):
        """Return the all-time total expenses for a user (used for balance)."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT IFNULL(SUM(amount), 0) FROM Expenses WHERE user_id = ?",
            (user_id,)
        )
        total = cursor.fetchone()[0]
        conn.close()
        return total

    # ==================================================================
    # BALANCE
    # ==================================================================
    def calculate_balance(self, user_id):
        """Return (total_income, total_expenses, balance) for a user."""
        income_total = self.total_income(user_id)
        expense_total = self.total_expenses(user_id)
        balance = income_total - expense_total
        return income_total, expense_total, balance


# Allow running this file directly to initialize/verify the database schema.
if __name__ == "__main__":
    db = Database()
    print(f"Database initialized successfully at: {db.db_name}")
