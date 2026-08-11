# backend.py
import paramiko
import socket
import subprocess
HOST = ''
PORT = 2200

class SimpleSSHServer(paramiko.ServerInterface):

    def get_allowed_auths(self, username):
        return "password,publickey"

    def check_auth_publickey(self, key):
        return paramiko.AUTH_SUCCESSFUL

    def check_channel_request(self, kind, channelID):
        return paramiko.OPEN_SUCCEEDED

    def check_channel_shell_request(self, channel):
        return True

    def check_channel_pty_request(self, c, t, w, h, p, ph, m):
        return True

    def get_banner(self):
        return ("This is MY SSH Server\n\r", "EN")

    def check_channel_exec_request(self, channel, command):
        try:
            res = subprocess.run(command, shell=True, stdout=subprocess.PIPE)
            channel.send(res.stdout)
            channel.send_exit_status(res.returncode)
        except Exception as err:
            print('exception: {}'.format(err))
            channel.send('An error occurred: {}\r\n'.format(err))
            channel.send_exit_status(255)
        finally:
            self.event.set()
        return True

    def check_auth_password(self, username, password):
        if password == "1999":    return paramiko.AUTH_SUCCESSFUL
        else:                     return paramiko.AUTH_FAILED

def handle_command(command):
    # Process the command and return the result
    #if command == "list files":
    #    return "\n".join(["file1.txt", "file2.txt"])
   # else:
   #     return "Unknown command"
    return "marco"

def init_server():
    server = SimpleSSHServer()
    try:
        server.host_key = paramiko.RSAKey(filename="host_key")
    except paramiko.SSHException:
        print("Host key not found. Generating a new one.")
        server.host_key = paramiko.RSAKey.generate(2048)
        server.host_key.write_private_key_file("host_key")

    server.listen_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.listen_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.listen_socket.bind((HOST, PORT))
    server.listen_socket.listen(5)
    print(f"Listening for SSH connections on {HOST}:{PORT}")

    return server

def main():
    #server = SimpleSSHServer()
    #server = init_server()
    try:
        host_key = paramiko.RSAKey(filename="host_key")
    except paramiko.SSHException:
        print("Host key not found. Generating a new one.")
        host_key = paramiko.RSAKey.generate(2048)
        host_key.write_private_key_file("host_key")

    listen_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listen_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    listen_socket.bind((HOST, PORT))
    listen_socket.listen(5)
    
    while True:

        print(f"Listening for SSH connections on {HOST}:{PORT}")
        client_socket, addr = listen_socket.accept()
        print(f"Connection from {addr}")
        transport = paramiko.Transport(client_socket)
        print("Starting SSH transport...")
        transport.set_gss_host(socket.getfqdn(""))
        transport.add_server_key(host_key)
        server = SimpleSSHServer()
        print("Starting SSH server...")
        transport.start_server(server=server)

        channel = transport.accept(timeout=60)
        if channel is None:
            transport.close()
            client_socket.close()
            continue

        if server.exec_command:
            command = server.exec_command
        else:
            command = channel.recv(1024).decode().strip()

        result = handle_command(command)
        channel.send(result)
        channel.close()
        transport.close()
        client_socket.close()

if __name__ == "__main__":
    main()