import socket

HOST = 'localhost'    # The remote host
PORT = 2200             # The same port as used by the server
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    
    s.connect((HOST, PORT))
    try:
        options = s.recv(1024).decode()
        while True:
            print(options)
            str = input("Enter your option: ")
            s.sendall(str.encode())
            if str == '1':
                print(s.recv(1024).decode())
                str = input()
                s.sendall(str.encode())
                print(s.recv(1024).decode())
                #print('Received', repr(data))
            elif str == '2':
                print(s.recv(1024).decode())
                break
    except Exception as e:
        print(f"An error occurred: {e}")
        print("Closing connection.")
        s.close()
    finally:
        print("Closing connection.")
        s.close()