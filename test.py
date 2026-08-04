
'''
This is a simple program to digitally allow employees to "punch" in and out for their shifts.
The program will run continuously, waiting for employee input. Only terminating when the user chooses to exit.
the employee enters their ID to clock in or out. and the ID is verified against a file containing the valid IDs.
Once the ID is verified, the program will log the date and time of the clock in or out event. 
The logged information will include the employee's ID, employee name, the date, and the time of the event.
the logged information will be stored in a log file that will be referenced at the end of the week/month.

The ID list will contain the list of valid employee IDs, and the employee names.

~Future Plans~
- Add a feature to allow employees to view their shift history.
- Implement an SQL Database instead of text files to allow for more efficient data management.
- implement a more robust authentication system.
- implement a GUI for end users to access time sheet and employee information.
- have the program run through a web interface instead of command line.
- implement a automatic employee file system that pulls employee data from a central database.
- implement encryption on the log file.
- implement system to hide user input since IDs are used for authentication.
- 

'''

from datetime import datetime
import sqlite3
import sys
import termios
import tty
import hashlib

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
                status TEXT NOT NULL,
                employee_id_hash TEXT,
                FOREIGN KEY (employee_id_hash) REFERENCES employees (id_hash)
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

#write to log accepts any string
def write_to_log(msg):
    with open("log.txt", "a") as f:
        f.write(msg + "\n")

#if input is given, set current date to inputted date by converting input into a datetime object
def date_set(current_date, input=None):
    if input is None:
            if current_date.day != datetime.now().day:
                current_date = datetime.now()
                print(f"Date changed to: {current_date.strftime("%m-%d-%Y")}")
                write_to_log(f"Date changed to: {current_date.strftime("%m-%d-%Y")}")
    else:
        current_date = datetime.strptime(input, "%m-%d-%Y")
        print(f"Date changed to: {current_date.strftime("%m-%d-%Y")}")
        write_to_log(f"Date changed to: {current_date.strftime("%m-%d-%Y")}")

# Read a hidden ID (for authentication purposes)
def read_hidden_id(first_digit):
    chars = [first_digit]

    while True:
        ch = getch()

        if ch in ("\r", "\n"):
            print()  # Move to the next line
            return "".join(chars)

        elif ch == "\x7f":  # Backspace
            if chars:
                chars.pop()

        elif ch.isdigit():
            chars.append(ch)

# Get a single character from stdin
def getch():
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        ch = sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    return ch

# Hash an employee ID
def hash_id(employee_id): # Hash an employee ID
    if isinstance(employee_id, str):  # If employee_id is a string, hash it.
        return hashlib.sha256(str(employee_id).encode()).hexdigest()
    else:  # If employee_id is already hashed, use it directly
        return employee_id

# Authenticate an employee
def authenticate(employee_id):
    hashed_id = hash_id(employee_id)

    conn = sqlite3.connect("employees.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT name FROM employees WHERE id_hash=? AND active=1",
        (hashed_id,)
    )

    result = cursor.fetchone()

    conn.close()

    if result:
        return result[0]
    return None

def main():
    db_file = "employees.db"
    employee_db = EmployeeDatabase(db_file)
    employee_db.create_tables()
    current_date = datetime.now()

    write_to_log(f"Program launched on: {current_date.strftime("%m-%d-%Y %I:%M:%S %p")}")

    while True: #program will run continuously until the user chooses to exit via 'q' or 'quit'

        #when the day changes, mark the new day
        date_set(current_date)
        #display menu
        print("Menu:")
        print("h - Help")
        print("a - Add employee")
        print("l - List employees")
        print("r - Remove employee")
        print("s - Search employee")
        print("t - View today's logs")
        print("u - Update employee information")
        print("q - Quit")
        print("Swipe card or enter ID manually: ", end="", flush=True)
        #input_msg = getpass("Swipe card or enter ID manually (press 'q' to quit): ")
        ch = getch()

        if ch.isalpha():
            print(ch)
            if ch == 'q': # quit
                print("Exiting program.")
                exit()
            elif ch == 'h': # help
                print("Help information goes here.")
            elif ch == 'a': # add employee
                print("Add new employee.")
                input_id = input("Enter new employee ID: ")
                input_name = input("Enter new employee name: ")
                employee_db.add_employee(input_id, input_name)
            elif ch == 'l': # list employees
                print("List all employees.")
                employee_db.list_employees()
            elif ch == 'r': # remove employee
                print("Remove employee.")
                input_id = input("Enter employee ID to remove: ")
                employee_db.remove_employee(input_id)
            elif ch == 's': # search employee
                print("Search employee.")
                input_id = input("Enter employee ID to search: ")
                employee_db.search_employee(input_id)
            elif ch == 't': # view today's logs
                print("View today's logs.")
                employee_db.view_today_logs()
            elif ch == 'u': # update employee info
                print("Update employee information.")
                input_id = input("Enter employee ID to update: ")
                input_name = input("Enter new employee name: ")
                employee_db.update_employee(input_id, input_name)

        if ch.isdigit():
            # Dont echo digits
            input_msg = read_hidden_id(ch)

            try:
                # Sanitize input
                if input_msg.isdigit(): # Check if the input is a valid integer, greater than 0 and 10 digits
                    
                    hashed_id = hash_id(input_msg) # hash ID 
                    hashed_id, employee_name = employee_db.authenticate(hashed_id)
                    print(f"Authenticated employee: {employee_name}")
                    status = employee_db.cursor.execute("SELECT status FROM employees WHERE id_hash=?", (hashed_id,)).fetchone()
                    if status[0] == 'OUT':
                        status = "IN"
                    else:
                        status = "OUT"
                    #input_msg = int(input_msg)
                    employee_db.update_status(hashed_id, status)

                    # Log timestamp
                    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    employee_db.log_timestamp(hashed_id, timestamp, status)
                    '''
                    # Check if the input ID is in the list of valid IDs
                    # The ID file has the format of "ID firstname lastname"
                     # with open("ids.txt", "r") as f:
                    #      file_ids = [line.strip() for line in f] 
                   #     ids = [line.split()[0] for line in file_ids]
                   #     names = [line.split()[1] + " " + line.split()[2] for line in file_ids]
                   #     status = [line.split()[3] for line in file_ids]

                    #if str(input_msg) in ids:
                    #    # Get the corresponding info for the ID, then log the event in the format: ID, Name, Date, Time (12-hour format), Status
                    #    status_temp = status[ids.index(str(input_msg))]
                    #    current_time = datetime.now().strftime("%m-%d-%Y %I:%M:%S %p")
                    #    name = names[ids.index(str(input_msg))]

                        # update status of employee that just punched in (C = Clock in, L = Clock out)
                    #    if status_temp == "IN":
                    #        status_temp = "OUT"
                    #    else:
                    #        status_temp = "IN"

                        # update the user changing the message based on employee status
                    #    if status_temp == "IN":
                    #    if status_temp == "IN":
                    #        print(f"Punch Accepted - {name} has clocked in.")
                    #    else:
                    #        print(f"Punch Accepted - {name} has clocked out.")

                        #update the status in the status list
                     #   status[ids.index(str(input_msg))] = status_temp

                        # Write employee data back to the file
                     #   with open("ids.txt", "w") as f:
                    #        for i, id in enumerate(ids):
                    #            f.write(f"{id} {names[i]} {status[i]}\n")

                        # Write the log entry to the log file, changing the status value to a readable string format
                    #    status_text = "Clocked in" if status_temp == "IN" else "Clocked out"
                    #    write_to_log(f"Time Punch: ID: {input_msg}, Name: {name}, Time: {current_time}, Status: {status_text}")
                        
                    #else:
                    #    print("Invalid Employee ID, please try again.")'''

            except Exception as e:
                    print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()