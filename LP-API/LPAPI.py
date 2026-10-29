import socket
import Data 
from Connections import Connections
import threading
HOST = '127.0.0.1'               # Symbolic name meaning all available interfaces
PORT = 50007              # Arbitrary non-privileged port
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        print(f"[CLIENT] Connecting to {HOST}:{PORT}...")
        threading.Thread(target=Connections, args=(server,), kwargs={}).start()
        # Connect to the server
        notConnected = True
        while True:
            while notConnected:
                try:
                    server.connect((HOST, PORT))
                    notConnected = False
                except ConnectionRefusedError:
                    pass
            try:
                server.settimeout(1)
                while True:
                    try:
                        # TODO: move this to a thread on a new fastAPI backend put towards the uiService

                        # if keyboard.is_pressed('q'):
                        #     server.sendall("BUY: 4 shares of stock AAA at price 200. Squid-Griggle".encode())
                        # elif keyboard.is_pressed('w'):
                        #     server.sendall("SELL: 3 shares of stock AAA at price 200. Squid-Griggle".encode())
                        try:
                            data = server.recv(1024).decode()
                        except ConnectionResetError:
                                server.close()
                                server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                                notConnected = True
                                break
                        if not data: break
                        Data.appendToData(data)
                    except TimeoutError:
                        pass
            except KeyboardInterrupt:
                print("\nProgram cancelled by user.")