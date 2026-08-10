import os
import tkinter as tk
from tkinter import messagebox
import socket
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import serialization, hashes
import pathlib

def process_employee_id(employee_id):
    # Load the server's public key
    with open('server_public_key.pem', 'rb') as f:
        server_public_key = serialization.load_pem_public_key(
            f.read(),
            password=None,
        )

    key = Fernet.generate_key()
    cipher_suite = Fernet(key)

    # Encrypt the employee ID
    encrypted_id = cipher_suite.encrypt(employee_id.encode())

    # Encrypt the encryption key using the server's public key
    encrypted_key = server_public_key.encrypt(
        key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    # Send the encrypted ID and key to the server via socket
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect(('localhost', 12345))
    client_socket.sendall(encrypted_key + b' ' + encrypted_id)
    response = client_socket.recv(1024).decode()
    messagebox.showinfo("Response", response)

    client_socket.close()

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

    employee_id = tk.Entry(window)
    employee_id.pack()

    button = tk.Button(window, text="Submit", command=lambda: process_employee_id(employee_id.get()))
    button.pack()

    def on_closing():
        if messagebox.askokcancel("Quit", "Do you want to quit?"):
            window.destroy()

    window.protocol("WM_DELETE_WINDOW", on_closing)

    window.mainloop()

def initialize_frontend():
    public_key = get_public_key()
    print(public_key)
    create_gui()


    
if __name__ == "__main__":
    initialize_frontend()
    create_gui()