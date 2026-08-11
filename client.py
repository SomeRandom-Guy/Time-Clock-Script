import socket

HOST = 'localhost'    # The remote host
PORT = 2200             # The same port as used by the server
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    
    s.connect((HOST, PORT))
    try:
        options = s.recv(1024).decode()
        while True:
            print(options)
            input = input("Enter your option: ")
            s.sendall(input.encode())
            if input == '1':
                print(s.recv(1024).decode())
                s.sendall(input("Enter your employee ID: ").encode())
                print(s.recv(1024).decode())
                #print('Received', repr(data))
            elif input == '2':
                print(s.recv(1024).decode())
                break
    except Exception as e:
        print(f"An error occurred: {e}")
        s.close()
    finally:
        s.close()