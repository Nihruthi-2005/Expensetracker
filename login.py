"""
login.py
--------
Tkinter window for user login. On success, it opens the Dashboard for
the authenticated user. Also provides a link to open the Register window.
"""

import tkinter as tk
from tkinter import ttk

from database import Database
from utils import is_empty, show_error


class LoginWindow:
    """The main login screen shown when the application starts."""

    def __init__(self, root):
        self.db = Database()
        self.root = root
        self.root.title("Personal Expense Tracker - Login")
        self.root.geometry("400x340")
        self.root.resizable(False, False)

        self.build_widgets()

    def build_widgets(self):
        """Create and lay out all labels, entries, and buttons."""
        title_label = ttk.Label(
            self.root, text="Personal Expense Tracker", font=("Segoe UI", 16, "bold")
        )
        title_label.pack(pady=(30, 5))

        subtitle_label = ttk.Label(self.root, text="Login to continue", font=("Segoe UI", 10))
        subtitle_label.pack(pady=(0, 20))

        form_frame = ttk.Frame(self.root)
        form_frame.pack(pady=5)

        # Username
        ttk.Label(form_frame, text="Username:").grid(row=0, column=0, sticky="w", padx=10, pady=10)
        self.username_entry = ttk.Entry(form_frame, width=25)
        self.username_entry.grid(row=0, column=1, padx=10, pady=10)

        # Password
        ttk.Label(form_frame, text="Password:").grid(row=1, column=0, sticky="w", padx=10, pady=10)
        self.password_entry = ttk.Entry(form_frame, width=25, show="*")
        self.password_entry.grid(row=1, column=1, padx=10, pady=10)

        # Pressing Enter in the password field triggers login
        self.password_entry.bind("<Return>", lambda event: self.handle_login())

        login_btn = ttk.Button(self.root, text="Login", command=self.handle_login)
        login_btn.pack(pady=15, ipadx=10)

        separator = ttk.Separator(self.root, orient="horizontal")
        separator.pack(fill="x", padx=40, pady=5)

        register_btn = ttk.Button(self.root, text="Create New Account", command=self.open_register)
        register_btn.pack(pady=10)

    def handle_login(self):
        """Validate credentials and open the Dashboard on success."""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if is_empty(username) or is_empty(password):
            show_error("Login Failed", "Please enter both username and password.")
            return

        user_id = self.db.validate_login(username, password)
        if user_id is None:
            show_error("Login Failed", "Invalid username or password.")
            self.password_entry.delete(0, tk.END)
            return

        # Successful login -> hide login window and open dashboard
        self.open_dashboard(user_id, username)

    def open_dashboard(self, user_id, username):
        """Hide the login window and launch the dashboard for this user."""
        from dashboard import Dashboard  # Local import avoids circular import issues

        self.root.withdraw()
        dashboard_window = tk.Toplevel(self.root)
        Dashboard(dashboard_window, self.root, user_id, username)

    def open_register(self):
        """Open the registration window as a child of the login window."""
        from register import RegisterWindow  # Local import for clarity/modularity

        RegisterWindow(self.root)


if __name__ == "__main__":
    # Allow standalone testing of the login window.
    root = tk.Tk()
    LoginWindow(root)
    root.mainloop()
