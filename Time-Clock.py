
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
from database import EmployeeDatabase
import socket
HOST = ''                 # Symbolic name meaning all available interfaces
PORT = 2200             # Arbitrary non-privileged port
MSG =   """
        Options:
        1. Clock In 
        2. Exit
        """

#write to log accepts any string
def write_to_log(msg):
    with open("log.txt", "a") as f:
        f.write(msg + "\n")

def main():

    db_file = "employees.db"
    employee_db = EmployeeDatabase(db_file)
    employee_db.create_tables()
    current_date = datetime.now()
    write_to_log(f"Program launched on: {current_date.strftime('%m-%d-%Y %I:%M:%S %p')}")

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind((HOST, PORT))
        except OSError as e:
            print(f"Unable to bind {HOST}:{PORT}: {e}")
            print("Make sure no other process is using this port, or change PORT in Time-Clock.py.")
            return

        s.listen(1)
        print(f"Server listening on {HOST}:{PORT}")
        conn, addr = s.accept()
    with conn:
        print('Connected by', addr)
        try:
            conn.sendall(MSG.encode()) #Send options to client
            while True:
                option = conn.recv(1024).decode()
                print(f'Received option: {option}')
                #process the option received from the client
                if option == '1':
                    conn.sendall(b"Enter your employee ID: ")
                    emp_id = conn.recv(1024).decode()
                    print('Received employee ID:', emp_id)
                    if employee_db.authenticate(emp_id):
                        current_time = datetime.now()
                        write_to_log(f"Employee {emp_id} clocked in at {current_time.strftime('%m-%d-%Y %I:%M:%S %p')}")
                        conn.sendall(b"Clock successful.")
                    else:
                        conn.sendall(b"Invalid employee ID.")
                elif option == '2':
                    conn.sendall(b"Exiting program.")
                    sys.exit(0)
        except Exception as e:
            print(f"An error occurred: {e}")
            print("Closing connection.")
            conn.close()
        finally:
            print("Closing connection.")
            conn.close()
        # data = conn.recv(1024)
        #print('Received', repr(data))
       # if(data == b'Hello'):
        #    print('Sending world')
        #    conn.sendall(b'world')
        #s.sendall(b'world')

        #while True:
            #data = conn.recv(1024)
            #conn.sendall(b'Hello, world')
            #data = conn.recv(1024)
           # if not data:
        #    break
            #conn.sendall(data)

if __name__ == "__main__":
    main()