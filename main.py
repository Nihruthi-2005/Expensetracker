"""
main.py
-------
Entry point for the Personal Expense Tracker application.
Run this file to start the program: `python main.py`

It initializes the SQLite database (creating tables if needed) and
launches the Login window, which is the starting screen of the app.
"""

import tkinter as tk

from database import Database
from login import LoginWindow


def main():
    """Initialize the database and start the Tkinter application."""
    # Ensure the database and tables exist before the GUI opens.
    Database()

    root = tk.Tk()
    LoginWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
