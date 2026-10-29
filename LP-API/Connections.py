import FastAPI
import Data
import socket

app = FastAPI()
server = socket.empty()

def Connections(Server):
    server = Server

@app.get("/")
def getInfo():
    return {"about": "This is an API for the world's best trading broker: Griggle"}

@app.get("/stockData/")
def readData():
    return Data.GetData()

@app.get("/stockData/:stockName")
def readMoreData(stockName: str):
    return Data.GetData(stockName)

@app.post("/request/:requestString")
def readMoreData(requestString: str):
    server.sendAll(requestString)