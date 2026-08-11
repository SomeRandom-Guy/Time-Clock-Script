import os
import tkinter as tk
from tkinter import messagebox
import socket
import os
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import paramiko

def encrypt_message(self, message):
    with open('public_key.pem', 'rb') as f:
        public_pem = f.read()
    from cryptography.hazmat.primitives import serialization, hashes
    from cryptography.hazmat.primitives.asymmetric import padding
    from cryptography.hazmat.backends import default_backend

    public_key = serialization.load_pem_public_key(
        public_pem,
        backend=default_backend()
    )

    symmetric_key = os.urandom(32)
    encrypted_symmetric_key = public_key.encrypt(
        symmetric_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    cipher_suite = Fernet(symmetric_key)
    encrypted_message = cipher_suite.encrypt(message.encode())

    return encrypted_symmetric_key + encrypted_message

def process_input(msg):
    msg_parts = msg.split(" ", 2)
    option = msg_parts[0]
    target = msg_parts[1] if len(msg_parts) > 1 else None
    data = msg_parts[2] if len(msg_parts) > 2 else None
    # encrypt user input using server public key
    try:
        if target and data:
            print(f"Option: {option}, Target: {target}, Payload: {data}")
        elif target:
            print(f"Option: {option}, Target: {target}")
        else:
            print(f"Option: {option}")
    except Exception as e:
        print(f"Error processing input: {e}")
   # encrypted_msg = encrypt_message(option + " " + target + " " + data)
    

    # Send the encrypted ID and key to the server via socket
    #client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    #client_socket.connect(('localhost', 12345))
   # client_socket.sendall(encrypted_msg)
    #response = client_socket.recv(1024).decode()
    #messagebox.showinfo("Response", response)

    #client_socket.close()

def get_public_key():
    cwd = os.getcwd()
    # Check if the public key file exists
    try:
        public_pem_file_path = os.path.join(cwd, 'public_key.pem')
        with open(public_pem_file_path, 'rb') as f:
            public_pem = f.read()
        return public_pem
    except FileNotFoundError:
        print("Public key file not found. Please ensure the backend has generated the keys.")
        return None

def create_gui():
    window = tk.Tk()
    window.title("Employee Attendance System")

    label = tk.Label(window, text="Enter Employee ID:")
    label.pack()

    user_input = tk.Entry(window)
    user_input.pack()

    button = tk.Button(window, text="Submit", command=lambda: process_input(public_key, "submit", user_input.get()))
    button.pack()

    def on_closing():
            window.destroy()

    window.protocol("WM_DELETE_WINDOW", on_closing)

    window.mainloop()

def cli_interface():
    while True:
        #display menu
        print("Menu:")
        print("c - Clock in/out")
        print("h - Help")
        print("a - Add employee")
        print("l - List employees")
        print("r - Remove employee")
        print("s - Search employee")
        print("t - View today's logs")
        print("u - Update employee information")
        print("q - Quit")
        print("Select an option: ", end="")

        ch = input()
        if ch.isalpha():
            #print(ch)
            if ch == 'q': # quit
                print("Exiting program.")
                exit()
            elif ch == 'h': # help
                print("Help information goes here.")
            elif ch == 'a': # add employee
                print("Add new employee.")
            elif ch == 'l': # list employees
                print("List all employees.")
                msg = ("l")
            elif ch == 'r': # remove employee
                print("Remove employee.")
            elif ch == 's': # search employee
                print("Search employee.")
            elif ch == 't': # view today's logs
                print("View today's logs.")
            elif ch == 'u': # update employee info
                print("Update employee information.")
            elif ch == 'c': # clock in/out
                print("Clock in/out.")
                msg = ("c " + input("Enter employee ID: "))
            else:
                print("Invalid option. Please try again.")
                break

        process_input(msg)

def initialize_frontend():
    #public_key = get_public_key()
    #print(public_key)
    #create_gui(public_key)
    cli_interface()
    
if __name__ == "__main__":
    initialize_frontend()
    create_gui()