import socket
HOST = '127.0.0.1'        
OLAPPORT = 49955
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        print(f"[CLIENT] Connecting to {HOST}:{OLAPPORT}...")
        server.connect((HOST, OLAPPORT))
        try:
            while True:
                # needs to call and update the internal data every time refresh is pressed
                # need to choose what data cube to show and any extra displays
                data = server.recv(1024)
                if not data: break
                print(data.decode())
        except KeyboardInterrupt:
            print("\nProgram cancelled by user.")