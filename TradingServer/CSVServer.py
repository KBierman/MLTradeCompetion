import csv
from datetime import datetime
import socket
import time
import threading
import pandas as pd

HOST = '127.0.0.1' 
PORT = 50007
SCREAMINGPORT = 39393
OLAPPORT = 49955
# name: [current PPU, current U unsold, U max]
stocks = dict({'AAA':[139, 139994,2000000]})
connections = []
addresses = []
checkTime = time.time()
def startup():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((HOST, PORT))
        server.listen()
        print(f"[SERVER] Listening on {HOST}:{PORT}...")        
        threading.Thread(target=outputStreamAll, args=(), kwargs={}).start()
        threading.Thread(target=outputStreamOLAP, args=(), kwargs={}).start()
        while True:
            conn, addr = server.accept()
            if (conn != ""):
                print(f"New Connection to {addr}\n")
                threading.Thread(target=connStream, args=(conn,addr,), kwargs={}).start()


def connStream(conn, addr):
        with conn:
            print('Connected by', addr)
            try:
                while True:
                    try:
                        data = conn.recv(1024).decode()
                    except ConnectionResetError:
                            print(f"Connection to {addr} closed.")
                            break
                    # buy orders are recieved as 'BUY: x shares of stock y at price z~ User-Broker'
                    # if the buy order is below sell value it will need a waiting list
                    print(data)
                    if (data[:5] == "BUY: "):
                        currentEndIndex = data.index(" shares")
                        stockAmount = float(data[5:currentEndIndex])
                        currentStartIndex = data.index("k") + 2
                        currentEndIndex = data.index(" at")
                        stock = data[currentStartIndex:currentEndIndex]
                        currentStartIndex = data.index("ce") + 3
                        currentEndIndex = data.index("~")
                        price = float(data[currentStartIndex:currentEndIndex])
                        currentStartIndex = currentEndIndex + 1
                        currentEndIndex = data.index("-")+1
                        user = data[currentStartIndex:currentEndIndex]
                        currentStartIndex = currentEndIndex + 1
                        broker = data[currentStartIndex:]
                        # TODO: next line
                        if (stocks.get(stock == None)):
                            conn.sendall("STOCK NOT FOUND".encode())
                        elif (stockAmount > (stocks[stock][2]-stocks[stock][1])):
                            conn.sendall("NOT ENOUGH STOCKS -> CANCELED".encode())
                        elif (price < stocks[stock][0]):
                            # TODO: waiting list
                            conn.sendall("NOT AT PRICE -> WAITING LIST".encode())
                        else:
                            if price > stocks[stock][0]:
                                stocks[stock][0] = price
                            else: 
                                stocks[stock][0] *= 1 + (.02 * 3)
                            addTransaction(user, broker, price, stock, stockAmount)
                            conn.sendall("BOUGHT".encode())
                    # sell orders are recieved as 'SELL: x shares of stock y at price z~ User-Broker'
                    # if the sell order is above buy value it will need a waiting list
                    elif (data[:6] == "SELL: "):
                        currentEndIndex = data.index(" shares")
                        stockAmount = float(data[6:currentEndIndex])
                        currentStartIndex = data.index("k") + 2
                        currentEndIndex = data.index(" at")
                        stock = data[currentStartIndex:currentEndIndex]
                        currentStartIndex = data.index("ce") + 3
                        currentEndIndex = data.index("~")
                        price = float(data[currentStartIndex:currentEndIndex])
                        currentStartIndex = currentEndIndex + 1
                        currentEndIndex = data.index("-")
                        user = data[currentStartIndex:currentEndIndex]
                        currentStartIndex = currentEndIndex + 1
                        broker = data[currentStartIndex:]
                        if (stocks.get(stock == None)):
                            conn.sendall("STOCK NOT FOUND".encode())
                        elif (price > stocks[stock][0]):
                            # TODO: waiting list
                            conn.sendall("NOT AT PRICE -> WAITING LIST".encode())
                        else:
                            if price < stocks[stock][0]:
                                stocks[stock][0] = price
                            else: 
                                stocks[stock][0] /= 1 + (.02 * 3)
                            addTransaction(user, broker, price, stock, stockAmount)
                            conn.sendall("SOLD".encode())
                    elif (data[:6] == "FIND: "):
                        stock = data[6:]
                        if stocks.get(stock) is not None:
                            conn.sendall((stock.join([str(item) for item in stocks[stock]])).encode())
                        else:
                            conn.sendall(f"{stock} not found".encode())
            except KeyboardInterrupt:
                print("Ended by user.")

def outputStreamAll():
    global checkTime
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        # Bind the socket to the address and port
        server.bind((HOST, SCREAMINGPORT))
        # Listen for incoming connections
        server.listen()
        print(f"[SERVER] Listening on {HOST}:{SCREAMINGPORT}...")
        threading.Thread(target=outputListener, args=(server,), kwargs={}).start()
        while True:
            if (time.time() >= checkTime):
                checkTime = (checkTime + 1) if time.time() == checkTime else (time.time()+1)
                # cost, stocks = readTotalStockFromUser("Billy", "AAA")
                # message = f"User Billy spent: {cost}$ on {stocks} stocks from AAA\n"
                valueOfStock = stocks["AAA"][0]* (stocks["AAA"][2]-stocks["AAA"][1])
                message = f"AAA {valueOfStock} {stocks['AAA'][0]} {time.time()}"
                for conn in connections:
                    print(message)
                    conn.sendall(message.encode('utf-8'))

def outputStreamOLAP():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((HOST, OLAPPORT))
        server.listen()
        print(f"[SERVER] Listening on {HOST}:{PORT}...") 
        while True:
            conn, addr = server.accept()       
            with conn:
                print('Connected by', addr)
                try:
                    while True:
                        try:
                            data = conn.recv(1024).decode()
                        except ConnectionResetError:
                                print(f"Connection to {addr} closed.")
                                break
                        print(data)
                        if (data[:5] == "BUY: "):
                            currentEndIndex = data.index(" shares")
                            stockAmount = float(data[5:currentEndIndex])
                            currentStartIndex = data.index("k") + 2
                            currentEndIndex = data.index(" at")
                            stock = data[currentStartIndex:currentEndIndex]
                            currentStartIndex = data.index("ce") + 3
                            currentEndIndex = data.index("~")
                            price = float(data[currentStartIndex:currentEndIndex])
                            currentStartIndex = currentEndIndex + 1
                            currentEndIndex = data.index("-")+1
                            user = data[currentStartIndex:currentEndIndex]
                            currentStartIndex = currentEndIndex + 1
                            broker = data[currentStartIndex:]
                            # TODO: next line
                            if (stocks.get(stock == None)):
                                conn.sendall("STOCK NOT FOUND".encode())
                            elif (stockAmount > (stocks[stock][2]-stocks[stock][1])):
                                conn.sendall("NOT ENOUGH STOCKS -> CANCELED".encode())
                            elif (price < stocks[stock][0]):
                                # TODO: waiting list
                                conn.sendall("NOT AT PRICE -> WAITING LIST".encode())
                            else:
                                if price > stocks[stock][0]:
                                    stocks[stock][0] = price
                                else: 
                                    stocks[stock][0] *= 1 + (.02 * 3)
                                addTransaction(user, broker, price, stock, stockAmount)
                                conn.sendall("BOUGHT".encode())
                except KeyboardInterrupt:
                    print("Ended by user.")

def outputListener(server):
    global connections
    global addresses
    while True:
        try:
            conn, addr = server.accept()
            if (conn != ""):
                print(f"New Connection to {addr}\n")
                connections.append(conn)
                addresses.append(addr)
        except ConnectionAbortedError:
            connections = []
            addresses = []
            server.bind((HOST, SCREAMINGPORT))
            server.listen()

file_path = './TradingServer/tradingDatabase.csv'
fieldnames = ['timestamp', 'account_id', 'broker', 'cost', 'stock', 'count']

def initialize_db():
    """Create the CSV file and write headers if it doesn't exist."""
    try:
        with open(file_path, 'x', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
    except FileExistsError:
        pass

def addTransaction(account_id, broker, cost, stockName, count):
    """Append a single transactional record safely."""
    initialize_db()
    record = {
        'timestamp': datetime.now().isoformat(),
        'account_id': account_id,
        'broker': broker,
        'cost': cost,
        'stock': stockName,
        'count': count
    }
    with open(file_path, 'a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writerow(record)

def readTotalStockFromUser(accountID, stock):
    """Read a single user's records safely."""
    initialize_db()

    chunks = []
    # Read the file in blocks of 10,000 rows at a time
    for chunk in pd.read_csv(
    file_path,
    usecols=['account_id', 'cost', 'stock', 'count'], chunksize=10000):
        if (not chunk.empty):
            filteredChunk = chunk[chunk['account_id'] == accountID]
            filteredChunk = chunk[chunk['stock'] == stock]
            chunks.append(filteredChunk)
    
    df = pd.concat(chunks, ignore_index=True) if chunks else pd.DataFrame()
    cash = 0
    stockCount = 0
    for i,row in df.iterrows():
        cash += row['cost']
        stockCount += row['count']
    return cash, stockCount

# constantly hold database output in memory and spit out ticks of current data
#   use a run up dataset to init for testing or use a starter with 0 purchases and using the estimated cost
# take in trade, verify compliance and purchase, then accept and async another thread to print reciept at micosecond timing
#   assume all trades are small enough to be brokered by the LP instantly
#   find all compliance and finance data for reciepts so that it can create a tax viable form if needed through the OLAP

startup()