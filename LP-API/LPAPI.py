import socket
import keyboard
HOST = '127.0.0.1'               # Symbolic name meaning all available interfaces
PORT = 50007              # Arbitrary non-privileged port
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        print(f"[CLIENT] Connecting to {HOST}:{PORT}...")
        # Connect to the server
        server.connect((HOST, PORT))
        server.settimeout(1)
        try:
            while True:
                try:
                    if keyboard.is_pressed('q'):
                        server.sendall("I want to buy 399".encode())
                    elif keyboard.is_pressed('w'):
                        server.sendall("I want to sell 399".encode())
                    data = server.recv(1024)
                    if not data: break
                    print(data.decode())
                except TimeoutError:
                    pass
        except KeyboardInterrupt:
            print("\nProgram cancelled by user.")