import socket
import Data 
from Connections import Connections
import threading
HOST = '127.0.0.1'         
PORT = 50007              
SCREAMINGPORT = 39393
def startup():
    threading.Thread(target=recievingSocket, args=(), kwargs={}).start()
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
            print(f"[CLIENT] Connecting to {HOST}:{PORT}...")
            threading.Thread(target=Connections, args=(server,), kwargs={}).start()
            notConnected = True
            while True:
                while notConnected:
                    try:
                        server.connect((HOST, PORT))
                        print("Main com connected")
                        notConnected = False
                        while True:
                            try:
                                server.sendall(b'') 
                            except ConnectionResetError:
                                    server.close()
                                    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                                    notConnected = True
                                    break
                            except ConnectionAbortedError:
                                    server.close()
                                    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                                    notConnected = True
                                    break
                    except ConnectionRefusedError:
                        pass

def recievingSocket():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
            print(f"[CLIENT] Connecting to {HOST}:{SCREAMINGPORT}...")
            notConnected = True
            while True:
                while notConnected:
                    try:
                        server.connect((HOST, SCREAMINGPORT))
                        print("Scream connected")
                        notConnected = False
                        while True:
                            try:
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
                    except ConnectionRefusedError:
                        pass

startup()