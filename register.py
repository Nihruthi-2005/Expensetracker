"""
register.py
------------
Tkinter window for registering a new user account.
Validates input, checks for duplicate usernames, and creates the account
in the Users table via the Database class.
"""

import tkinter as tk
from tkinter import ttk

from database import Database
from utils import (
    is_empty,
    is_valid_username,
    is_valid_password,
    show_error,
    show_success,
)


class RegisterWindow:
    """A Toplevel window that lets a new user create an account."""

    def __init__(self, parent, on_success=None):
        """
        parent     -> the Tk root or parent window that opened this window
        on_success -> optional callback invoked after successful registration
                       (used to return the user to the login screen)
        """
        self.db = Database()
        self.on_success = on_success

        self.window = tk.Toplevel(parent)
        self.window.title("Personal Expense Tracker - Register")
        self.window.geometry("420x360")
        self.window.resizable(False, False)

        self.build_widgets()

    def build_widgets(self):
        """Create and lay out all labels, entries, and buttons."""
        title_label = ttk.Label(
            self.window, text="Create a New Account", font=("Segoe UI", 16, "bold")
        )
        title_label.pack(pady=20)

        form_frame = ttk.Frame(self.window)
        form_frame.pack(pady=10)

        # Username
        ttk.Label(form_frame, text="Username:").grid(row=0, column=0, sticky="w", padx=10, pady=10)
        self.username_entry = ttk.Entry(form_frame, width=28)
        self.username_entry.grid(row=0, column=1, padx=10, pady=10)

        # Password
        ttk.Label(form_frame, text="Password:").grid(row=1, column=0, sticky="w", padx=10, pady=10)
        self.password_entry = ttk.Entry(form_frame, width=28, show="*")
        self.password_entry.grid(row=1, column=1, padx=10, pady=10)

        # Confirm Password
        ttk.Label(form_frame, text="Confirm Password:").grid(row=2, column=0, sticky="w", padx=10, pady=10)
        self.confirm_entry = ttk.Entry(form_frame, width=28, show="*")
        self.confirm_entry.grid(row=2, column=1, padx=10, pady=10)

        hint_label = ttk.Label(
            self.window,
            text="Username: 3-20 chars (letters, numbers, _)\nPassword: at least 4 characters",
            foreground="gray",
            justify="center",
        )
        hint_label.pack(pady=5)

        register_btn = ttk.Button(self.window, text="Register", command=self.handle_register)
        register_btn.pack(pady=15, ipadx=10)

        cancel_btn = ttk.Button(self.window, text="Cancel", command=self.window.destroy)
        cancel_btn.pack()

    def handle_register(self):
        """Validate form input and create the new user account."""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()

        # --- Validation ---
        if is_empty(username) or is_empty(password) or is_empty(confirm):
            show_error("Registration Failed", "All fields are required.")
            return

        if not is_valid_username(username):
            show_error(
                "Registration Failed",
                "Username must be 3-20 characters and contain only letters,\n"
                "numbers, or underscores.",
            )
            return

        if not is_valid_password(password):
            show_error("Registration Failed", "Password must be at least 4 characters long.")
            return

        if password != confirm:
            show_error("Registration Failed", "Passwords do not match.")
            return

        if self.db.username_exists(username):
            show_error("Registration Failed", f"Username '{username}' is already taken.")
            return

        # --- Create the account ---
        created = self.db.create_user(username, password)
        if created:
            show_success("Success", "Account created successfully! You can now log in.")
            if self.on_success:
                self.on_success()
            self.window.destroy()
        else:
            # Extremely unlikely race condition (duplicate username slipped through)
            show_error("Registration Failed", "That username was just taken. Please try another.")


if __name__ == "__main__":
    # Allow standalone testing of the registration window.
    root = tk.Tk()
    root.withdraw()  # Hide the empty root window
    RegisterWindow(root)
    root.mainloop()
