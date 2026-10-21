import socket
import keyboard
HOST = '127.0.0.1'               # Symbolic name meaning all available interfaces
PORT = 50007              # Arbitrary non-privileged port
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        print(f"[CLIENT] Connecting to {HOST}:{PORT}...")
        # Connect to the server
        server.connect((HOST, PORT))
        try:
            while True:
                if keyboard.is_pressed('t'):
                    print("Booster?")
                    server.sendall("BOOSTER".encode())
                data = server.recv(1024)
                if not data: break
                print(data.decode())
        except KeyboardInterrupt:
            print("\nProgram cancelled by user.")

# TODO: test ui frameworks and create a socket bound ui that constantly updates to show what is going on within the server