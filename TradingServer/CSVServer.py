import csv
from datetime import datetime
import socket
import time

HOST = '127.0.0.1'    # The remote host
PORT = 50007
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    # Bind the socket to the address and port
    server.bind((HOST, PORT))
    # Listen for incoming connections
    server.listen()
    print(f"[SERVER] Listening on {HOST}:{PORT}...")
    conn, addr = server.accept()
    with conn:
        conn.settimeout(1)
        print('Connected by', addr)
        while True:
            message = f"Stream data: {time.time()}\n"
            print(message)
            
            # Send data as bytes
            conn.sendall(message.encode('utf-8'))
            
            # Control the stream rate (e.g., once per second)
            try:
                data = conn.recv(1024)
                if not data: break
                if (data == "BOOSTER".encode()):
                    print("BOOSTER GOLD")
                    conn.sendall("GOLD".encode())
            except socket.timeout:
                pass
            finally:
                server.close()

file_path = './TradingServer/tradingDatabase.csv'
fieldnames = ['transaction_id', 'timestamp', 'account_id', 'amount', 'type']

def initialize_db():
    """Create the CSV file and write headers if it doesn't exist."""
    try:
        with open(file_path, 'x', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
    except FileExistsError:
        pass

def add_transaction(tx_id, account_id, amount, tx_type):
    """Append a single transactional record safely."""
    initialize_db()
    record = {
        'transaction_id': tx_id,
        'timestamp': datetime.now().isoformat(),
        'account_id': account_id,
        'amount': amount,
        'type': tx_type
    }
    with open(file_path, 'a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writerow(record)

# alter to use socket to connect to the lp once built
# add_transaction('t1001', 'acc_123', 150.75, 'CREDIT')

# constantly hold database output in memory and spit out ticks of current data
#   use a run up dataset to init for testing or use a starter with 0 purchases and using the estimated cost
# take in trade, verify compliance and purchase, then accept and async another thread to print reciept at micosecond timing
#   assume all trades are small enough to be brokered by the LP instantly
#   find all compliance and finance data for reciepts so that it can create a tax viable form if needed through the OLAP