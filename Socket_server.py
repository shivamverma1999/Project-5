import socket

# Server configuration
HOST = '127.0.0.1'  # Localhost (loopback) address
PORT = 65432        # Port to listen on

# Create a TCP/IP socket
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

# Bind the socket to the IP and port
server_socket.bind((HOST, PORT))

# Enable the server to accept connections (the argument 1 means the server can queue 1 client)
server_socket.listen(1)
print(f"Server listening on {HOST}:{PORT}...")

# Accept a client connection
client_socket, client_address = server_socket.accept()
print(f"Connection established with {client_address}")

try:
    # Communication with the client
    while True:
        # Receive data from the client (up to 1024 bytes)
        data = client_socket.recv(1024)
        
        if not data:
            break  # If no data is received, the client has disconnected
        
        print(f"Received from client: {data.decode()}")
        
        # Send a response back to the client
        response = input("Enter response to client: ")  # You can change this to any automated response
        client_socket.sendall(response.encode())

finally:
    # Close the client connection
    client_socket.close()
    # Close the server socket (optional, for cleanup)
    server_socket.close()
    print("Server closed.")
