# frontend.py
import paramiko
import socket

def main():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        client.connect(
            hostname="localhost",
            port=2200,
            username="testuser",
            password="secret",
            look_for_keys=False,
            allow_agent=False,
        )
        print("Connected to the SSH server.")
        sftp_obj = client.open_sftp()
        print(f"sftp_obj.listdir()")
        #response = stdout.read().decode().strip()
        print("Backend response:", response)
    except paramiko.ssh_exception.BadHostKeyException:
        print("Host key verification failed.")
    except paramiko.ssh_exception.AuthenticationException:
        print("Authentication failed.")
    except paramiko.ssh_exception.SSHException as e:
        print(f"SSH connection failed: {e}")
    except socket.error as e:
        print(f"Socket error: {e}")
    except paramiko.ssh_exception.NoValidConnectionsError as e:
        print(f"No valid connections: {e}")
        #response = channel.recv(1024).decode().strip()
        print("Backend response:", response)
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    main()