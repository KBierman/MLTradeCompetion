import fastapi
import Data
import socket
import uvicorn
import random

app = fastapi.FastAPI()
server = None
competitors = {}
allPossibleBots = "ML-Large,ML-Dumb,ML-Smart,Day-Night,Special"
class Connections:
    def __init__(self, Server):
        global server
        server = Server
        print(f"Launching server on http://{"127.0.0.1"}:{8080}")
        uvicorn.run(app, host="127.0.0.1", port=8080)

    @app.get("/")
    def getInfo():
        return {"about": "This is an API for the world's best trading broker: Griggle"}
    
    @app.get("/init/")
    def getInfo():
        return {"data": list(Data.dayData.keys())}

    @app.post("/setBots/:allBots/:user")
    def readMoreData(allBots: int, user: str):
        global competitors
        try:
            competitors = [bot for i, bot in enumerate(allPossibleBots.split(",")) if (allBots >> i) & 1]
            competitors.append(user)
            return {"data": competitors}
        except:
            return {"data": "Error in loading competitors."}

    @app.get("/stockData/today/")
    def readData():
        return {"data": Data.getAllDayData()}

    @app.get("/stockData/today/:stockName")
    def readMoreData(stockName: str):
        return {"data": Data.getDayData(stockName), "competitors": Connections.getCompetitorStatus()}

    @app.get("/stockData/")
    def readData():
        return {"data": Data.getAllLongData()}

    @app.get("/stockData/:stockName")
    def readMoreData(stockName: str):
        return {"data": Data.getLongData(stockName), "competitors": Connections.getCompetitorStatus()}

#   buy orders are recieved as 'BUY: x shares of stock y at price z~ User-Broker'

    @app.post("/sell/:requestString")
    def readMoreData(requestString: str):
        if "SELL: " in requestString:
            global server
            if server is not None:
                server.sendall(f"{requestString}-Broker".encode())
                try:
                    print("Its looking")
                    data = server.recv(1024).decode()
                except ConnectionResetError:
                        server.close()
                        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                        notConnected = True
                        con = Connections(server)
                return {"data": data}
            return {"data": "No connection to database."}
        return {"data": "Improper formatting."}
    
    @app.post("/buy/:requestString")
    def readMoreData(requestString: str):
        if "BUY: " in requestString:
            global server
            if server is not None:
                server.sendall(f"{requestString}-Broker".encode())
                try:
                    print("Its looking")
                    data = server.recv(1024).decode()
                except ConnectionResetError:
                        server.close()
                        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                        notConnected = True
                        con = Connections(server)
                return {"data": data}
            return {"data": "No connection to database."}
        return {"data": "Improper formatting."}

    @app.post("/request/:requestString")
    def readMoreData(requestString: str):
        global server
        if server is not None:
            server.sendall(("FIND: " + requestString).encode())
            try:
                print("Its looking")
                data = server.recv(1024).decode()
            except ConnectionResetError:
                    server.close()
                    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    notConnected = True
                    con = Connections(server)
            return {"data": data}
        return {"data": "No connection to database."}

    def getCompetitorStatus():
        # swap this to the bot server and it will return the list as name:profit,name:profit
        output = ""
        for bot in competitors:
            if output != "":
                output += f",{bot}:{random.randint(800, 1200)}"
            else:
                output = f"{bot}:{random.randint(800, 1200)}"
        return output