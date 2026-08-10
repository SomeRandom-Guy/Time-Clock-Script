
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
import os
import socket
import threading
from cryptography.fernet import Fernet
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes
import sys
from database import Database as db

class Backend:
    def __init__(self, db_file=None):
        if db_file:
            if not os.path.exists(db_file):
                open(db_file, 'w').close()  # Create the file if it doesn't exist
        else:
            if not os.path.exists('database.db'):
                open('database.db', 'w').close()  # Create the file if it doesn't exist
            db_file = 'database.db'

        #initilize the database object using database.py and create the tables if they don't exist. Also generate the PEM files for encryption.
        self.db = db.Database(db_file)
        self.db.create_tables()
        self.generate_pem_file()  # Generate the PEM files for encryption
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.bind(('localhost', 12345))
        self.server_socket.listen(5)

    def start_listener(self):
        print("Server started. Listening for incoming connections...")
        while True:
            client_socket, address = self.server_socket.accept()
            print(f"Connected to {address}")
            client_handler = threading.Thread(target=self.handle_client, args=(client_socket,))
            client_handler.start()
    
        try:
            data = client_socket.recv(1024).decode() #data arrives encrypted, so we need to decrypt it before processing
            key_str, encrypted_id_str = data.split(" ")

            print(f"Received key: {key_str}")  # Print the received key for debugging
            print(f"Received encrypted ID: {encrypted_id_str}")  # Print the received encrypted ID for debugging
            key = key_str.encode()
            encrypted_id = encrypted_id_str.encode()

            cipher_suite = Fernet(key)
            decrypted_id = cipher_suite.decrypt(encrypted_id).decode()

            employee_name = employee_db.authenticate(decrypted_id)
            if employee_name:
                status = employee_db.cursor.execute("SELECT status FROM employees WHERE id_hash=?", (employee_db.hash_id(decrypted_id),)).fetchone()
                if status[0] == 'OUT':
                    new_status = "IN"
                else:
                    new_status = "OUT"
                employee_db.update_status(decrypted_id, new_status)

                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                employee_db.log_timestamp(decrypted_id, timestamp, new_status)

                response = f"Punch Accepted - {employee_name} has clocked {new_status.lower()}."
            else:
                response = "Invalid Employee ID, please try again."

            client_socket.sendall(response.encode())
        except Exception as e:
            error_msg = f"An error occurred while processing the request: {e}"
            client_socket.sendall(error_msg.encode())
    def handle_client(self, client_socket):
        while True:
            encrypted_message = client_socket.recv(1024)
            if not encrypted_message:
                break
            message = self.decrypt_message(encrypted_message)
            if message == "exit":
                break
            response = self.process_message(message)
            encrypted_response = self.encrypt_message(response)
            client_socket.sendall(encrypted_response)
        client_socket.close()

    def generate_pem_file():
        # Create a new RSA key pair
        key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )

        # Get the current working directory
        cwd = os.getcwd()

        # check if PEM files already exist, if they do, overwrite them with new keys. This is to ensure that the keys are always up to date and secure.
        if os.path.exists(os.path.join(cwd, 'private_key.pem')) or os.path.exists(os.path.join(cwd, 'public_key.pem')):
            print('PEM files already exist. Overwriting with new keys.')
            os.remove(os.path.join(cwd, 'private_key.pem'))
            os.remove(os.path.join(cwd, 'public_key.pem'))

        # Create the PEM files
        private_pem_file_path = os.path.join(cwd, 'private_key.pem')
        public_pem_file_path = os.path.join(cwd, 'public_key.pem')

        # Create the private PEM file
        private_pem = key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        with open(private_pem_file_path, 'wb') as f:
            f.write(private_pem)

        # Create the public PEM file
        public_pem = key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        with open(public_pem_file_path, 'wb') as f:
            f.write(public_pem)

        # Change the permissions of the private PEM file to make it readable only by the server
        os.chmod(private_pem_file_path, 0o600)

        # Print a message to indicate that the PEM files have been generated
        print('PEM files generated successfully.')
