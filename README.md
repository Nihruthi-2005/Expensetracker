# Personal Expense Tracker

A desktop application for tracking personal income and expenses, built entirely with **Python**, **SQLite**, and **Tkinter**. Designed as a clean, beginner-friendly, resume-ready example of a full CRUD desktop application built without any external frameworks or libraries.

## Project Overview

Personal Expense Tracker is a multi-user desktop app that lets each user register an account, log in securely, and manage their own income and expense records. Users can add, view, update, delete, and search their financial records, and generate monthly summary reports showing total income, total expenses, and net balance — broken down by category.

The entire application is built using only the Python standard library (`sqlite3` and `tkinter`), making it easy to run on any machine with Python installed, with zero external dependencies.

## Features

1. **User Registration** – create a new account with a unique username and password
2. **User Login** – secure login with credential validation
3. **Home Dashboard** – at-a-glance summary of income, expenses, and balance, with navigation to every feature
4. **Add Income** – record new income with source, amount, and date
5. **Add Expense** – record new expenses with category, amount, description, and date
6. **View Income** – browse all income records in a sortable table
7. **View Expenses** – browse all expense records in a sortable table
8. **Update Income** – edit an existing income record
9. **Update Expense** – edit an existing expense record
10. **Delete Income** – remove an income record (with confirmation prompt)
11. **Delete Expense** – remove an expense record (with confirmation prompt)
12. **Search Expenses** – search expenses by category or description
13. **Search Income** – search income by source
14. **Monthly Expense Summary** – total expenses for a selected month/year, broken down by category
15. **Monthly Income Summary** – total income for a selected month/year
16. **Calculate Balance** – automatic Income − Expense balance calculation, shown on the dashboard and in reports
17. **Exit Application** – clean shutdown from the dashboard

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Core application logic |
| SQLite (`sqlite3`) | Persistent local database storage |
| Tkinter (`tkinter`, `ttk`) | Graphical user interface |
| Object-Oriented Programming | Modular, maintainable code structure |

No external packages, frameworks, or libraries (Flask, Django, Streamlit, Pandas, etc.) are used — this project is 100% standard library.

## Folder Structure

```
PersonalExpenseTracker/
├── main.py           # Application entry point
├── database.py       # SQLite connection, schema, and all CRUD operations
├── login.py          # Login window
├── register.py       # Registration window
├── dashboard.py       # Home dashboard with navigation and balance summary
├── income.py         # Add / View / Update / Delete / Search income
├── expense.py         # Add / View / Update / Delete / Search expenses
├── reports.py         # Monthly income/expense/balance reports
├── utils.py            # Shared validation and UI helper functions
├── expense.db          # SQLite database file (auto-created on first run)
├── README.md
└── requirements.txt
```

## Installation Steps

1. **Install Python 3.8 or later** if you don't already have it: https://www.python.org/downloads/

2. **Download or clone this project** into a folder on your machine.

3. **Verify Tkinter is available** (it ships with Python by default on Windows/macOS).
   On Linux, if needed:
   ```bash
   sudo apt-get install python3-tk
   ```

4. **Run the application** from the project folder:
   ```bash
   python main.py
   ```
   or, on some systems:
   ```bash
   python3 main.py
   ```

5. On first run, `expense.db` and all required tables are created automatically — no manual database setup needed.

6. **Register a new account** from the login screen, then log in to start tracking your income and expenses.

## How to Use

1. Launch the app and click **Create New Account** to register.
2. Log in with your new username and password.
3. From the **Dashboard**, use the navigation buttons to:
   - Add income or expenses
   - View or search existing records
   - Click any row in a table to load it into the edit form for updating or deleting
   - Open **Monthly Reports** to see income/expense totals and category breakdowns for any month
4. Your balance (Income − Expenses) updates automatically on the dashboard.

## Screenshots

*(Add screenshots of the Login, Dashboard, Add Income/Expense, and Reports screens here once you run the app.)*

```
screenshots/
├── login.png
├── dashboard.png
├── add_expense.png
├── view_income.png
└── monthly_report.png
```

## Future Enhancements

- Export income/expense data to CSV
- Add password hashing (e.g. `hashlib`) for stronger security
- Add data visualization (charts) using a lightweight charting approach
- Support recurring income/expense entries
- Add budget-setting and over-budget alerts per category
- Dark mode theme toggle
- Multi-currency support

## License

This project is open for personal and educational use.
