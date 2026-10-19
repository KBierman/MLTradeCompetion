import csv
from datetime import datetime
import socket
import time
import threading
import pandas as pd

HOST = '127.0.0.1'    # The remote host
PORT = 50007
connections = []
addresses = []
checkTime = time.time()
def startup():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        # Bind the socket to the address and port
        server.bind((HOST, PORT))
        # Listen for incoming connections
        server.listen()
        print(f"[SERVER] Listening on {HOST}:{PORT}...")        
        threading.Thread(target=outputStreamAll, args=(), kwargs={}).start()
        while True:
            conn, addr = server.accept()
            if (conn != ""):
                print(f"New Connection to {addr}\n")
                connections.append(conn)
                addresses.append(addr)
                threading.Thread(target=connStream, args=(conn,addr,), kwargs={}).start()


def connStream(conn, addr):
        with conn:
            print('Connected by', addr)
            try:
                while True:
                    data = conn.recv(1024)
                    if (data == "BOOSTER".encode()):
                        print("BOOSTER GOLD")
                        add_transaction('Billy', 150.75, 'CREDIT')
                        conn.sendall("GOLD".encode())
            except KeyboardInterrupt:
                print("Ended by user.")

def outputStreamAll():
    global checkTime
    while True:
        if (time.time() >= checkTime):
            checkTime = (checkTime + 1) if time.time() == checkTime else (time.time()+1)
            message = f"User cash: {readTotal("Billy")}\n"
            for conn in connections:
                print(message)
                conn.sendall(message.encode('utf-8'))

file_path = './TradingServer/tradingDatabase.csv'
fieldnames = ['timestamp', 'account_id', 'amount', 'type']

def initialize_db():
    """Create the CSV file and write headers if it doesn't exist."""
    try:
        with open(file_path, 'x', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
    except FileExistsError:
        pass

def add_transaction(account_id, amount, tx_type):
    """Append a single transactional record safely."""
    initialize_db()
    record = {
        'timestamp': datetime.now().isoformat(),
        'account_id': account_id,
        'amount': amount,
        'type': tx_type
    }
    with open(file_path, 'a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writerow(record)

def readTotal(accountID):
    """Read a single user's records safely."""
    initialize_db()
    df = pd.read_csv(
    file_path,
    usecols=['account_id', 'amount'],  # Only load these two columns
    index_col='account_id',             # Use the 'Date' column as the row index
)
    cash = 0
    for i, row in df.iterrows():
        if i == accountID:
            cash += row['amount']
    return cash

# alter to use socket to connect to the lp once built
# add_transaction('t1001', 'acc_123', 150.75, 'CREDIT')

# constantly hold database output in memory and spit out ticks of current data
#   use a run up dataset to init for testing or use a starter with 0 purchases and using the estimated cost
# take in trade, verify compliance and purchase, then accept and async another thread to print reciept at micosecond timing
#   assume all trades are small enough to be brokered by the LP instantly
#   find all compliance and finance data for reciepts so that it can create a tax viable form if needed through the OLAP

startup()
# print(readTotal("Billy"))