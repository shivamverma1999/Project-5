import socket,time, os, argparse, subprocess


#netsim_cli.py     Uses "asyncio" as an external library

class instrument:
    def __init__(self, ip, port):
        self.ip = ip
        self.port = port
        self.connection = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    def connect(self):
        try:
            connection = self.connection.connect((self.ip, self.port))
            time.sleep(2)
            
        except Exception as e:
            print(f"Exception while connecting to server: {e}")

    def listen(self):
        self.connection.bind((self.ip,self.port))
        self.connection.listen(1)
        print(f"Server listening on given IP and port")
        cl_socket, cl_address = self.connection.accept()
        print(f"Connection established with {cl_socket}")
        while True:
            data = cl_socket.recv(2048)
            print(f"Received from client: {data.decode()}")
            response = input("Enter response to client: ")  # You can change this to any automated response
            cl_socket.sendall(response.encode())
        

    def send_command(self, command):
        try:
            self.connection.sendall(f"{command}\n".encode())
            time.sleep(2)
            response = self.connection.recv(4026).decode().strip()
            return response
        except Exception as e:
            print(f"Error sending command to server: {e}")

    def disconnect(self):
        try:
            self.connection.close()
        except Exception as e:
            print(f"Can't disconnect: {e}")

def parse_hp(s):
    h, p = s.split(":")
    return h, int(p)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--address", "-i")
    args = ap.parse_args()
    client = parse_hp(args.address)
    app = instrument(*client)

    choice = input("Enter listening mode or connecting mode (l/c): ")

    while choice:
        if choice == 'c':            
            app.connect()
            while True:
                cmd = input("Enter Command to send to the client: ")
                print(app.send_command(cmd))
                more = input("Enter more commmand (Y/N): ")
                if more == 'Y' or more == 'y':
                    continue
                if more != 'Y' and more != 'y':
                    app.disconnect()
                    break
            break

        if choice == 'l':
            app.listen()
            break

        else:
            choice = input("Enter again (l/c): ")

        

