import sqlite3

class Database:
    def __init__(self, db_file):
        self.conn = sqlite3.connect(db_file)
        self.cursor = self.conn.cursor()

    def create_tables(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                status TEXT NOT NULL
            )
        """)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS timestamps (
                id INTEGER PRIMARY KEY,
                employee_id INTEGER NOT NULL,
                timestamp DATETIME NOT NULL,
                status TEXT NOT NULL,
                FOREIGN KEY (employee_id) REFERENCES employees (id)
            )
        """)
        self.conn.commit()

    def add_employee(self, employee_id, name, status):
        self.cursor.execute("INSERT INTO employees (id, name, status) VALUES (?, ?, ?)", (employee_id, name, status))
        self.conn.commit()

    def get_employee(self, employee_id):
        self.cursor.execute("SELECT * FROM employees WHERE id=?", (employee_id,))
        return self.cursor.fetchone()

    def update_status(self, employee_id, status):
        self.cursor.execute("UPDATE employees SET status=? WHERE id=?", (status, employee_id))
        self.conn.commit()

    def log_timestamp(self, employee_id, timestamp, status):
        self.cursor.execute("INSERT INTO timestamps (employee_id, timestamp, status) VALUES (?, ?, ?)", (employee_id, timestamp, status))
        self.conn.commit()

    def close(self):
        self.conn.close()