import os
import tkinter as tk
from tkinter import messagebox
import socket
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import serialization, hashes
import pathlib
#import 

def process_input(user_input, public_key):

    # encrypt user input using server public key
    encrypted_msg = public_key.encrypt(
        user_input.encode(),
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None 
        ))
    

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

    user_input = tk.Entry(window)
    user_input.pack()

    button = tk.Button(window, text="Submit", command=lambda: process_input(user_input.get(),))
    button.pack()

    def on_closing():
        if messagebox.askokcancel("Quit", "Do you want to quit?"):
            window.destroy()

    window.protocol("WM_DELETE_WINDOW", on_closing)

    window.mainloop()

def initialize_frontend():
    public_key = get_public_key()
    print(public_key)
    create_gui(public_key)
    
if __name__ == "__main__":
    initialize_frontend()
    create_gui()