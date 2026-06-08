# SQLite database operations
import sqlite3

# Used for date validation
from datetime import datetime


# Custom exception for validation errors.
class ValidationError(Exception):
    pass


# Class responsible for validating user data before database entry.
class UserValidator:

    @staticmethod
    def validate_register(username_raw, password_raw, confirm_password_raw):

        # Remove whitespace from inputs.
        username = username_raw.strip()
        password = password_raw.strip()
        confirm_password = confirm_password_raw.strip()

        # Check for empty fields.
        if not username or not password or not confirm_password:
            raise ValidationError("Username and password fields cannot be empty.")

        # Check password length.
        if len(password) < 6:
            raise ValidationError("Password must be at least 6 characters.")

        # Check if passwords match.
        if password != confirm_password:
            raise ValidationError("Passwords do not match.")

        return username, password

    @staticmethod
    def validate_login(username_raw, password_raw):

        # Remove whitespace from inputs.
        username = username_raw.strip()
        password = password_raw.strip()

        # Check for empty fields.
        if not username or not password:
            raise ValidationError("Username and password fields cannot be empty.")

        return username, password


# Class responsible for validating category data before database entry.
class CategoryValidator:

    @staticmethod
    def validate(name_raw, type_raw):

        # Remove whitespace from inputs.
        name = name_raw.strip()
        category_type = type_raw.strip()

        # Check for empty category name.
        if not name:
            raise ValidationError("Category name cannot be empty.")

        # Check if category type is selected.
        if not category_type:
            raise ValidationError("Category type must be selected.")

        # Category type must be either income or expense.
        if category_type not in ("income", "expense"):
            raise ValidationError("Category type must be income or expense.")

        return name, category_type


# Class responsible for validating transaction data before database entry.
class TransactionValidator:

    @staticmethod
    def validate(amount_raw, category_id_raw, date_raw, description_raw):

        # Remove whitespace from inputs.
        amount_text = amount_raw.strip()
        category_id_text = str(category_id_raw).strip()
        date_text = date_raw.strip()
        description = description_raw.strip()

        # Check for empty required fields.
        if not amount_text or not category_id_text or not date_text:
            raise ValidationError("Amount, category and date fields cannot be empty.")

        # Check if amount is a valid number.
        try:
            amount = float(amount_text)

        except (ValueError, TypeError):
            raise ValidationError("Amount must be a valid number.")

        # Amount must be greater than zero.
        if amount <= 0:
            raise ValidationError("Amount must be greater than zero.")

        # Check if category id is a valid integer.
        try:
            category_id = int(category_id_text)

        except (ValueError, TypeError):
            raise ValidationError("Category must be selected.")

        # Check date format.
        # Accepted format: YYYY-MM-DD
        try:
            datetime.strptime(date_text, "%Y-%m-%d")

        except ValueError:
            raise ValidationError("Date must be in YYYY-MM-DD format.")

        return amount, category_id, date_text, description


# Class responsible for database interactions.
class FinanceDatabase:

    def __init__(self, db_name="finance.db"):
        self.db_name = db_name

    def get_connection(self):

        # Create and return database connection.
        return sqlite3.connect(self.db_name)

    def create_tables(self):

        # This method creates all required tables if they do not exist.
        with self.get_connection() as conn:
            cur = conn.cursor()

            # Users table stores application users.
            cur.execute("""
                        CREATE TABLE IF NOT EXISTS Users
                        (
                            uid
                            INTEGER
                            PRIMARY
                            KEY
                            AUTOINCREMENT,
                            username
                            TEXT
                            UNIQUE,
                            password
                            TEXT
                        );
                        """)

            # Categories table stores income and expense categories.
            # Each category belongs to one user.
            cur.execute("""
                        CREATE TABLE IF NOT EXISTS Categories
                        (
                            cid
                            INTEGER
                            PRIMARY
                            KEY
                            AUTOINCREMENT,
                            uid
                            INTEGER,
                            name
                            TEXT,
                            type
                            TEXT,
                            FOREIGN
                            KEY
                        (
                            uid
                        ) REFERENCES Users
                        (
                            uid
                        )
                            );
                        """)
            # Income table stores income records.
            # Each income record belongs to one user and one category.
            cur.execute("""
                        CREATE TABLE IF NOT EXISTS Income
                        (
                            iid
                            INTEGER
                            PRIMARY
                            KEY
                            AUTOINCREMENT,
                            uid
                            INTEGER,
                            cid
                            INTEGER,
                            amount
                            REAL,
                            date
                            TEXT,
                            description
                            TEXT,
                            FOREIGN
                            KEY
                        (
                            uid
                        ) REFERENCES Users
                        (
                            uid
                        ),
                            FOREIGN KEY
                        (
                            cid
                        ) REFERENCES Categories
                        (
                            cid
                        )
                            );
                        """)
            # Expenses table stores expense records.
            # Each expense record belongs to one user and one category.
            cur.execute("""
                        CREATE TABLE IF NOT EXISTS Expenses
                        (
                            eid
                            INTEGER
                            PRIMARY
                            KEY
                            AUTOINCREMENT,
                            uid
                            INTEGER,
                            cid
                            INTEGER,
                            amount
                            REAL,
                            date
                            TEXT,
                            description
                            TEXT,
                            FOREIGN
                            KEY
                        (
                            uid
                        ) REFERENCES Users
                        (
                            uid
                        ),
                            FOREIGN KEY
                        (
                            cid
                        ) REFERENCES Categories
                        (
                            cid
                        )
                            );
                        """)

    # User Operations

    def save_user(self, username, password):

        # Insert a new user into Users table.
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("INSERT INTO Users(username, password) VALUES (?, ?)", (username, password))

    def get_user(self, username, password):

        # Check if username and password match a record.
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM Users WHERE username = ? AND password = ?", (username, password))
            return cur.fetchone()

    def username_exists(self, username):

        # Check if username already exists.
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM Users WHERE username = ?", (username,))
            return cur.fetchone()

    # Category Operations
    def save_category(self, uid, name, category_type):

        # Insert a new category for the current user.
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("INSERT INTO Categories(uid, name, type) VALUES (?, ?, ?)", (uid, name, category_type))

    def get_categories(self, uid, category_type=None):

        # Get categories of a user.
        # If category_type is given, only income or expense categories are returned.

        with self.get_connection() as conn:
            cur = conn.cursor()

            if category_type:
                cur.execute("SELECT * FROM Categories WHERE uid = ? AND type = ?", (uid, category_type))

            else:
                cur.execute("SELECT * FROM Categories WHERE uid = ?", (uid,))

            return cur.fetchall()

    def category_exists(self, uid, name, category_type):

        # Check if same category already exists for this user.
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM Categories WHERE uid = ? AND name = ? AND type  = ?", (uid, name, category_type))
            return cur.fetchone()

    def delete_category(self, cid):

        # Delete selected category from Categories table.
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM Categories WHERE cid=?", (cid,))

    def update_category(self, cid, name, category_type):

        # Update selected category record.
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("UPDATE Categories SET name = ?, type = ? WHERE cid = ?", (name, category_type, cid))

    def create_default_categories(self, uid):

        # Create default categories for new users.
        default_categories = [

            # Income categories
            (uid, "Salary", "income"),
            (uid, "Scholarship", "income"),
            (uid, "Freelance", "income"),
            (uid, "Investment", "income"),

            # Expense categories
            (uid, "Food", "expense"),
            (uid, "Transportation", "expense"),
            (uid, "Shopping", "expense"),
            (uid, "Entertainment", "expense"),
            (uid, "Bills", "expense"),
            (uid, "Healthcare", "expense"),
            (uid, "Education", "expense"),
            (uid, "Travel", "expense"),

        ]

        with self.get_connection() as conn:
            cur = conn.cursor()

            # executemany is used because multiple default categories
            # are inserted with a single SQL statement.
            cur.executemany("INSERT INTO Categories(uid, name, type) VALUES (?, ?, ?)", default_categories)

    # Income Operations
    def save_income(self, uid, cid, amount, date, description):

        # Insert a new income record.
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                        INSERT INTO Income(uid, cid, amount, date, description)
                        VALUES (?, ?, ?, ?, ?)
                        """, (uid, cid, amount, date, description))

    def get_income(self, uid):

        # Get all income records of the current user.
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                        SELECT i.iid, c.name, i.amount, i.date, i.description
                        FROM Income i
                                 LEFT JOIN Categories c ON i.cid = c.cid
                        WHERE i.uid = ?
                        """, (uid,))

            return cur.fetchall()

    def delete_income(self, iid):

        # Delete selected income record.
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM Income WHERE iid = ?", (iid,))

    def update_income(self, iid, cid, amount, date, description):

        # Update selected income record.
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                        UPDATE Income
                        SET cid         = ?,
                            amount      = ?,
                            date        = ?,
                            description = ?
                        WHERE iid = ?
                        """, (cid, amount, date, description, iid))

            # Expense Operations

    def save_expense(self, uid, cid, amount, date, description):

        # Insert a new expense record.
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                        INSERT INTO Expenses(uid, cid, amount, date, description)
                        VALUES (?, ?, ?, ?, ?)
                        """, (uid, cid, amount, date, description))

    def get_expenses(self, uid):

        # Get all expense records of the current user.
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                        SELECT e.eid, c.name, e.amount, e.date, e.description
                        FROM Expenses e
                                 LEFT JOIN Categories c ON e.cid = c.cid
                        WHERE e.uid = ?
                        """, (uid,))

            return cur.fetchall()

    def delete_expense(self, eid):

        # Delete selected expense record.
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM Expenses WHERE eid = ?", (eid,))

    def update_expense(self, eid, cid, amount, date, description):

        # Update selected expense record.
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                        UPDATE Expenses
                        SET cid         = ?,
                            amount      = ?,
                            date        = ?,
                            description = ?
                        WHERE eid = ?
                        """, (cid, amount, date, description, eid))

            # Dashboard and Report Operations

    def get_total_income(self, uid):

        # Calculate total income of the current user.
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT SUM(amount) FROM Income WHERE uid = ?", (uid,))
            result = cur.fetchone()
            return result[0] or 0

    def get_total_expenses(self, uid):

        # Calculate total expenses of the current user.
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT SUM(amount) FROM Expenses WHERE uid = ?", (uid,))
            result = cur.fetchone()
            return result[0] or 0

    def get_balance(self, uid):

        # Calculate remaining balance.
        income = self.get_total_income(uid)
        expense = self.get_total_expenses(uid)

        return income - expense

    def get_expense_by_category(self, uid):

        # Used for pie chart.
        # Returns total expense amount grouped by category.
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                        SELECT c.name, SUM(e.amount)
                        FROM Expenses e
                                 LEFT JOIN Categories c ON e.cid = c.cid
                        WHERE e.uid = ?
                        GROUP BY c.name
                        """, (uid,))

            return cur.fetchall()

    def get_monthly_income_expense(self, uid):

        # Used for bar chart.
        # Returns monthly income and expense data.
        with self.get_connection() as conn:
            cur = conn.cursor()

            # substr(date, 1, 7)
            # 1  -> start from first character
            # 7  -> take first 7 characters
            # Used to group transactions by month.

            cur.execute("""
                        SELECT substr(date, 1, 7), SUM(amount)
                        FROM Income
                        WHERE uid = ?
                        GROUP BY substr(date, 1, 7)
                        """, (uid,))

            income_data = cur.fetchall()

            cur.execute("""
                        SELECT substr(date, 1, 7), SUM(amount)
                        FROM Expenses
                        WHERE uid = ?
                        GROUP BY substr(date, 1, 7)
                        """, (uid,))

            expense_data = cur.fetchall()

            return income_data, expense_data

    def get_all_users(self):
        with self.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT uid, username FROM Users")
            return cur.fetchall()

    def delete_user(self, uid):
        with self.get_connection() as conn:
            cur = conn.cursor()

            cur.execute("DELETE FROM Income WHERE uid = ?", (uid,))
            cur.execute("DELETE FROM Expenses WHERE uid = ?", (uid,))
            cur.execute("DELETE FROM Categories WHERE uid = ?", (uid,))
            cur.execute("DELETE FROM Users WHERE uid = ?", (uid,))




if __name__ == '__main__':
    db = FinanceDatabase()
    db.create_tables()

    print("Database initialized.")


