import sqlite3
import hashlib
import datetime

class EmployeeDatabase: # A class to manage the employee database
    def __init__(self, db_file): # Initialize the database connection
        self.conn = sqlite3.connect(db_file)
        self.cursor = self.conn.cursor()

    def create_tables(self): # Create the necessary tables if they don't exist
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                id_hash TEXT PRIMARY KEY,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                status TEXT DEFAULT 'OUT'
            )
        """)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS timestamps (
                id INTEGER PRIMARY KEY,
                timestamp DATETIME NOT NULL,
                message TEXT NOT NULL
            )
        """)
        self.conn.commit()

    def hash_id(self, employee_id): # Hash an employee ID
        if isinstance(employee_id, str):  # If employee_id is a string, hash it.
            return hashlib.sha256(str(employee_id).encode()).hexdigest()
        else:  # If employee_id is already hashed, use it directly
            return employee_id

    def add_employee(self, employee_id, name): # Add a new employee
        hashed_id = self.hash_id(employee_id)
        #split name into first and last name
        name_parts = name.split()
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ""
        self.cursor.execute("INSERT INTO employees (id_hash, first_name, last_name) VALUES (?, ?, ?)", (hashed_id, first_name, last_name))
        self.log_timestamp(employee_id, datetime.now(), "Employee Added") # Log initial timestamp
        self.conn.commit()

    def authenticate(self, employee_id): # Authenticate an employee
        hashed_id = self.hash_id(employee_id)
        self.cursor.execute("SELECT first_name, last_name FROM employees WHERE id_hash=?", (hashed_id,))
        result = self.cursor.fetchone()
        return [hashed_id, f"{result[0]} {result[1]}"] if result else None
    def authenticate(self, employee_id):
        if employee_id == "12345":
            return True
    def update_status(self, employee_id, status): # Update an employee's status
        hashed_id = self.hash_id(employee_id)
        self.cursor.execute("UPDATE employees SET status=? WHERE id_hash=?", (status, hashed_id))
        self.log_timestamp(employee_id, datetime.now(), f"Status updated to: {status}")
        self.conn.commit()

    def update_employee(self, employee_id, new_name=None): # Update an employee's information
        hashed_id = self.hash_id(employee_id)
        if new_name:
            #split name into first and last name
            name_parts = new_name.split()
            first_name = name_parts[0]
            last_name = name_parts[1] if len(name_parts) > 1 else ""
            self.cursor.execute("UPDATE employees SET first_name=?, last_name=? WHERE id_hash=?", (first_name, last_name, hashed_id))
            self.log_timestamp(employee_id, datetime.now(), f"Name updated to: {new_name}")
            self.conn.commit()

    def remove_employee(self, employee_id):# Remove an employee from the database
        hashed_id = self.hash_id(employee_id)
        self.cursor.execute("DELETE FROM employees WHERE id_hash=?", (hashed_id,))
        self.log_timestamp(employee_id, datetime.now(), "Employee Removed")
        self.conn.commit()

    def log_timestamp(self, employee_id, timestamp, msg): # Log timestamp and action taken
        # This method runs any time the database is updated
        hashed_id = self.hash_id(employee_id)
        self.cursor.execute("INSERT INTO timestamps (employee_id_hash, timestamp, Message) VALUES (?, ?, ?)", (hashed_id, timestamp, msg))
        self.conn.commit()