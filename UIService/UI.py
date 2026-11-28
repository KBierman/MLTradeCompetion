# startup is ml_project/Scripts/activate.bat
from PySide6 import QtGui, QtCore, QtWidgets
import pyqtgraph as pg
from random import randint
import sys
import json
from urllib import request, parse

stocks = ["None"]
competitors = ["User", "gef", "deede", "ejed", "ML-Supreme", "Bruh", "oooooo"]
host = "127.0.0.1"
port = "8080"

buyTable = {}
connected = False

class CandlestickItem(pg.GraphicsObject):
    def __init__(self, data):
        """
        data: list or array of tuples/lists containing:
              (time/index, open, close, low, high)
        """
        super().__init__()
        self.data = data
        if len(self.data) > 0: 
            self.generatePicture()
        
    def setData(self, data):
        """Update candle data and redraw the item."""
        self.data = data
        if len(self.data) > 0: 
            self.generatePicture()
            self.prepareGeometryChange()
            self.update()

    def generatePicture(self):
        # Pre-render the candlesticks to a QPicture for better performance
        self.picture = QtGui.QPicture()
        p = QtGui.QPainter(self.picture)
        
        # Define colors/pens
        bullishPen = pg.mkPen('g')
        bullishBrush = pg.mkBrush('g')
        bearishPen = pg.mkPen('r')
        bearishBrush = pg.mkBrush('r')
        
        # Width of the candle body (adjust based on your x-axis scale)
        w = 0.3  

        for x, openVal, closeVal, lowVal, highVal in self.data:
            if openVal < closeVal:
                p.setPen(bullishPen)
                p.setBrush(bullishBrush)
            else:
                p.setPen(bearishPen)
                p.setBrush(bearishBrush)
            
            # Draw the wick (low to high)
            p.drawLine(QtCore.QPointF(x, lowVal), QtCore.QPointF(x, highVal))
            
            # Draw the body (open to close)
            p.drawRect(QtCore.QRectF(x - w, openVal, w * 2, closeVal - openVal))
            
        p.end()

    def paint(self, p, *args):
        p.drawPicture(0, 0, self.picture)

    def boundingRect(self):
        # Required by PyQtGraph to know the redraw boundaries
        return QtCore.QRectF(self.picture.boundingRect())

class MainWindow(QtWidgets.QMainWindow):
    viewStock = ""
    name = ""
    bots = 0b11111
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MLTrading Service")

        self.stackedContainer = QtWidgets.QStackedWidget()

        accountWidget = QtWidgets.QWidget()
        accountLayout = QtWidgets.QVBoxLayout(accountWidget)
        accountLabel = QtWidgets.QLabel("ACCOUNT")
        accountLabel.setMinimumHeight(50)
        accountLayout.addWidget(accountLabel)

        self.accountInput = QtWidgets.QLineEdit()
        accountLayout.addWidget(self.accountInput)

        accountButton = QtWidgets.QPushButton("Make Account")
        accountButton.clicked.connect(self.verifyName)
        accountLayout.addWidget(accountButton)

        self.stackedContainer.addWidget(accountWidget)


        botWidget = QtWidgets.QWidget()
        botLayout = QtWidgets.QVBoxLayout(botWidget)
        botLabel = QtWidgets.QLabel("BOTS")
        botLabel.setMinimumHeight(50)
        botLayout.addWidget(botLabel)

        for i, bot in enumerate("ML-Large,ML-Dumb,ML-Smart,Day-Night,Special".split(",")):
            checkLabel = QtWidgets.QCheckBox(bot)
            checkLabel.setMaximumHeight(30)
            checkLabel.setCheckState(QtCore.Qt.CheckState.Checked)
            checkLabel.stateChanged.connect(lambda state, revInd = i: self.changeBotState(state, revInd))
            botLayout.addWidget(checkLabel)
        botButton = QtWidgets.QPushButton("Make Bot")
        botButton.clicked.connect(self.verifyBots)
        botLayout.addWidget(botButton)

        self.stackedContainer.addWidget(botWidget)


        centralWidget = QtWidgets.QWidget()
        self.stackedContainer.addWidget(centralWidget)
        self.setCentralWidget(self.stackedContainer)
        mainLayout = QtWidgets.QVBoxLayout()

        # top half
        topLayout = QtWidgets.QHBoxLayout()

        # top left is the stock candle view and selection buttons
        topLeftLayout = QtWidgets.QVBoxLayout()
        topLeftLayout.setContentsMargins(10, 0, 20, 20)

        self.scrollArea = QtWidgets.QScrollArea(self)
        self.stockbox = QtWidgets.QWidget()
        self.stockbox.setBaseSize(500,100)
        self.topLeftButtonsLayout = QtWidgets.QHBoxLayout(self.stockbox)
        self.topLeftButtonsLayout.setContentsMargins(0,0,0,0)
        self.topLeftButtonsLayout.setSpacing(0)
        self.topLeftButtonsLayout.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeft)

        topRightLayout = QtWidgets.QVBoxLayout()
        topRightLayout.setContentsMargins(20, 0, 10, 20)

        for i, stock in enumerate(stocks):
            btn = QtWidgets.QPushButton(stock)
            if i == 0:
                btn.setDisabled(True)
                self.viewStock = stock
                print(self.viewStock)
            btn.setMinimumHeight(40)
            btn.clicked.connect(
                lambda checked=False, s=stock: self.setButtonDown(s)
            )
            self.topLeftButtonsLayout.addWidget(btn)

        self.scrollArea.setHorizontalScrollBarPolicy(
            QtCore.Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        self.scrollArea.setVerticalScrollBarPolicy(
            QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.scrollArea.setWidget(self.stockbox)

        topLeftLayout.addWidget(self.scrollArea)

        self.plotGraph = pg.PlotWidget()
        self.plotGraph.setLabel('left', 'Current Share Price', units='USD')
        self.plotGraph.setLabel('bottom', 'Time', units='s')
        tickCheck(self, stock)

        self.plotGraph.setBackground('w')

        pen = pg.mkPen(color=(255, 0, 0))
        self.dataLine = self.plotGraph.plot(self.x, self.y, pen=pen)
        self.candleItem = CandlestickItem(self.data)
        self.plotGraph.addItem(self.candleItem)
        self.scatter = pg.ScatterPlotItem(
            self.x, 
            self.y, 
            size=5, 
            brush='b',
            hoverable=True,           
            hoverSymbol='o',           
            hoverSize=10,              
            hoverBrush='r',            
            hoverPen=pg.mkPen('w', width=2),
            tip='X: {x:.2f}\nY: {y:.2f}\nLabel: {data}'.format
        )
        self.plotGraph.addItem(self.scatter)

        topLeftLayout.addWidget(self.plotGraph)
        self.timer = QtCore.QTimer()
        self.timer.setInterval(1000)
        self.timer.timeout.connect(
                lambda checked=False, s=stock: tickCheck(self,s))


        topLayout.addLayout(topLeftLayout)

        # top right is the leaderboard (pulled from server or lp?)
        self.label = QtWidgets.QLabel("Leaderboard")
        self.label.setMinimumHeight(40)
        self.label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        topRightLayout.addWidget(self.label)

        self.box = QtWidgets.QWidget()
        self.box.setBaseSize(400,900)
        self.topRightLeaderboardLayout = QtWidgets.QVBoxLayout(self.box)

        self.pixmapHuman = QtGui.QPixmap("./UIService/images/human.png")
        self.pixmapRobot = QtGui.QPixmap("./UIService/images/robot.png")
        for i, name in enumerate(competitors):
            row = QtWidgets.QWidget()
            row.setMinimumWidth(200)
            row.setMinimumHeight(30)
            rowLayout = QtWidgets.QHBoxLayout(row)
            labelIndex = QtWidgets.QLabel(str(i))
            labelIndex.setMinimumHeight(40)
            labelIndex.setMinimumWidth(20)
            rowLayout.addWidget(labelIndex)
            labelImage = QtWidgets.QLabel()
            labelImage.setStyleSheet("background-color: #ffffff;")
            labelImage.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
            labelImage.setPixmap(self.pixmapHuman if name == self.name else self.pixmapRobot)
            rowLayout.addWidget(labelImage)
            labelName = QtWidgets.QLabel(name)
            labelName.setMinimumHeight(40)
            rowLayout.addWidget(labelName)
            rowLayout.addStretch(1)
            self.topRightLeaderboardLayout.addWidget(row)

        self.scrollLeaderboard = QtWidgets.QScrollArea(self)
        
        self.scrollLeaderboard.setHorizontalScrollBarPolicy(
            QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.scrollLeaderboard.setVerticalScrollBarPolicy(
            QtCore.Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        self.scrollLeaderboard.setWidget(self.box)
        topRightLayout.addWidget(self.scrollLeaderboard)

        topLayout.addLayout(topRightLayout)

        mainLayout.addLayout(topLayout)

        # Bottom half       
        bottomLayout = QtWidgets.QHBoxLayout()

        # bottom left is the inputs for buying and selling
        bottomLeftLayout = QtWidgets.QVBoxLayout()

        self.labelBuy = QtWidgets.QLabel("BUY:")
        self.labelBuy.setMinimumHeight(20)
        self.labelBuy.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeft)

        bottomLeftLayout.addWidget(self.labelBuy)
        bottomLeftBuyLayout = QtWidgets.QHBoxLayout()

        self.enterBuyShares = QtWidgets.QLineEdit("10")
        self.enterBuyShares.setValidator(QtGui.QIntValidator(0, 999999, self.enterBuyShares))
        self.enterBuyShares.setMaximumHeight(25)
        self.enterBuyShares.setMaximumWidth(60)
        bottomLeftBuyLayout.addWidget(self.enterBuyShares)
        self.enterBuyText = QtWidgets.QLabel(" shares at price $")
        self.enterBuyText.setMinimumHeight(10)
        self.enterBuyText.setMaximumWidth(120)
        bottomLeftBuyLayout.addWidget(self.enterBuyText)
        self.enterBuyPrice = QtWidgets.QLineEdit("100")
        self.enterBuyPrice.setValidator(QtGui.QIntValidator(0, 999999, self.enterBuyPrice))
        self.enterBuyPrice.setMaximumHeight(25)
        self.enterBuyPrice.setMaximumWidth(60)
        bottomLeftBuyLayout.addWidget(self.enterBuyPrice)
        self.enterBuyPrice.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeft)
        self.buyButton = QtWidgets.QPushButton("BUY")
        self.buyButton.setMinimumHeight(25)
        self.buyButton.clicked.connect(self.verifyBuy)
        bottomLeftBuyLayout.addWidget(self.buyButton)
        bottomLeftBuyLayout.addStretch(1)

        bottomLeftLayout.addLayout(bottomLeftBuyLayout)
        
        self.labelSell = QtWidgets.QLabel("SELL:")
        self.labelSell.setMinimumHeight(20)
        self.labelSell.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeft)

        bottomLeftLayout.addWidget(self.labelSell)
        bottomLeftSellLayout = QtWidgets.QHBoxLayout()

        self.enterSellShares = QtWidgets.QLineEdit("10")
        self.enterSellShares.setValidator(QtGui.QIntValidator(0, 999999, self.enterSellShares))
        self.enterSellShares.setMaximumHeight(25)
        self.enterSellShares.setMaximumWidth(60)
        bottomLeftSellLayout.addWidget(self.enterSellShares)
        self.enterSellText = QtWidgets.QLabel(" shares at price $")
        self.enterSellText.setMinimumHeight(10)
        self.enterSellText.setMaximumWidth(120)
        bottomLeftSellLayout.addWidget(self.enterSellText)
        self.enterSellPrice = QtWidgets.QLineEdit("100")
        self.enterSellPrice.setValidator(QtGui.QIntValidator(0, 999999, self.enterSellPrice))
        self.enterSellPrice.setMaximumHeight(25)
        self.enterSellPrice.setMaximumWidth(60)
        self.enterSellPrice.textEdited.connect(self.refreshTable)
        bottomLeftSellLayout.addWidget(self.enterSellPrice)
        self.enterSellPrice.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeft)
        self.sellButton = QtWidgets.QPushButton("SELL")
        self.sellButton.setMinimumHeight(25)
        self.sellButton.clicked.connect(self.verifySell)
        bottomLeftSellLayout.addWidget(self.sellButton)
        bottomLeftSellLayout.addStretch(1)

        bottomLeftLayout.addLayout(bottomLeftSellLayout)
        bottomLayout.addLayout(bottomLeftLayout)

        # bottom right is the tabled total payout for the current stock at the current input price
        # | order               | total shares | total payout at current price |
        bottomRightLayout = QtWidgets.QVBoxLayout()

        self.orderTable = QtWidgets.QTableWidget(2,3)
        self.orderTable.setMinimumWidth(600)

        self.orderTable.setHorizontalHeaderLabels(["Orders", "Shares", "Payout"])
        self.orderTable.setColumnWidth(0, 100)
        self.orderTable.setColumnWidth(1, 100)
        self.orderTable.setColumnWidth(2, 160)
        self.orderTable.setItem(1,0,QtWidgets.QTableWidgetItem("Total"))
        self.orderTable.setItem(1,1,QtWidgets.QTableWidgetItem("0"))
        self.orderTable.setItem(1,2,QtWidgets.QTableWidgetItem("0"))
        bottomRightLayout.addWidget(self.orderTable)
        bottomLayout.addLayout(bottomRightLayout)
        bottomLayout.addStretch(1)

        mainLayout.addLayout(bottomLayout)
        centralWidget.setLayout(mainLayout)

        self.timer.start()

    def verifyName(self):
        if self.accountInput.text().strip():
            self.stackedContainer.setCurrentIndex(1)
            self.name = self.accountInput.text()

    def changeBotState(self, state, index):
        self.bots ^= 1 << (len("ML-Large,ML-Dumb,ML-Smart,Day-Night,Special".split(",")) - 1 - index)
    
    def verifyBots(self):
        print(self.bots)
        if self.bots != 0:
            try:
                req = request.Request(f"http://{host}:{port}/setBots/:allBots/:user?allBots={self.bots}&user={self.name}", data="".encode())
                with request.urlopen(req) as response:
                        print(f"Status Code: {response.status}")
                        if response.status == 200:
                            htmlContent = response.read().decode('utf-8')
                            print(htmlContent)
                            if htmlContent != '{"data":"Error in loading competitors."}':
                                self.stackedContainer.setCurrentIndex(2)
                        else:
                            print("Failure to connect")
            except Exception as e:
                print(f"API REFUSED CONNECTION {e}")

# 'BUY: x shares of stock y at price z~ User-Broker'
    def verifyBuy(self):
        if self.enterBuyPrice != "" and self.enterBuyShares != "":
            message = f"BUY%3A {self.enterBuyShares.text()} shares of stock {self.viewStock} at price {self.enterBuyPrice.text()}~ {self.name}".replace(" ", "%20")
            try:
                req = request.Request(f"http://{host}:{port}/buy/:requestString?requestString={message}", data="".encode())
                with request.urlopen(req) as response:
                        print(f"Status Code: {response.status}")
                        if response.status == 200:
                            htmlContent = response.read().decode('utf-8')
                            print(htmlContent)
                            if htmlContent == '{"data":"BOUGHT"}':
                                buyTable[self.viewStock].append([float(self.enterBuyShares.text()), float(self.enterBuyPrice.text())])
                                self.refreshTable()
                        else:
                            print("Failure to connect")
            except Exception as e:
                print(f"API REFUSED CONNECTION {e}")

    def verifySell(self):
        if self.enterSellPrice != "" and self.enterSellShares != "":
            message = f"SELL%3A {self.enterSellShares.text()} shares of stock {self.viewStock} at price {self.enterSellPrice.text()}~ {self.name}".replace(" ", "%20")
            try:
                req = request.Request(f"http://{host}:{port}/sell/:requestString?requestString={message}", data="".encode())
                with request.urlopen(req) as response:
                    print(f"Status Code: {response.status}")
                    if response.status == 200:
                        htmlContent = response.read().decode('utf-8')
                        print(htmlContent)
                        if htmlContent == '{"data":"SOLD"}':
                            selling = float(self.enterSellShares.text())
                            for i,item in enumerate(buyTable[self.viewStock]):
                                if (item[0] <= selling):
                                    selling -= item[0]
                                    buyTable[self.viewStock].pop(i)
                                    if selling == 0:
                                        break
                                else:
                                    buyTable[self.viewStock][1] -= (buyTable[self.viewStock][0]/buyTable[self.viewStock][1])*selling
                                    buyTable[self.viewStock][0] -= selling
                                    break
                            self.refreshTable()
                    else:
                        print("Failure to connect")
            except Exception as e:
                print(f"API REFUSED CONNECTION {e}")

    def refreshTable(self):
        self.orderTable.setRowCount(len(buyTable[self.viewStock])+1)
        shareTotal = 0
        priceTotal = 0
        for i, order in enumerate(buyTable[self.viewStock]):
            self.orderTable.setItem(i,0, QtWidgets.QTableWidgetItem("Bought"))
            self.orderTable.setItem(i, 1, QtWidgets.QTableWidgetItem(str(order[0])))
            shareTotal += order[0]
            self.orderTable.setItem(i, 2, QtWidgets.QTableWidgetItem(str((order[0] * float(self.enterSellPrice.text())) - (order[0] * order[1]))))
            priceTotal += (order[0] * float(self.enterSellPrice.text())) - (order[0] * order[1])
        self.orderTable.setItem(self.orderTable.rowCount()-1, 0, QtWidgets.QTableWidgetItem("Total"))
        self.orderTable.setItem(self.orderTable.rowCount()-1, 1, QtWidgets.QTableWidgetItem(str(shareTotal)))
        self.orderTable.setItem(self.orderTable.rowCount()-1, 2, QtWidgets.QTableWidgetItem(str(priceTotal)))

    def setButtonDown(self, name):
        widgets = self.stockbox.findChildren(QtWidgets.QPushButton)
        for widg in widgets:
            widg.setDisabled(widg.text() == name)

    def clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
            elif item.layout() is not None:
                self.clear_layout(item.layout())

    def setLeaderboard(self):    
        self.clear_layout(self.topRightLeaderboardLayout)
        for i, name in enumerate(competitors):
            row = QtWidgets.QWidget()
            row.setMinimumWidth(200)
            row.setMinimumHeight(30)
            rowLayout = QtWidgets.QHBoxLayout(row)
            labelIndex = QtWidgets.QLabel(str(i))
            labelIndex.setMinimumHeight(40)
            labelIndex.setMinimumWidth(20)
            rowLayout.addWidget(labelIndex)
            labelImage = QtWidgets.QLabel()
            labelImage.setStyleSheet("background-color: #ffffff;")
            labelImage.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
            labelImage.setPixmap(self.pixmapHuman if name == self.name else self.pixmapRobot)
            rowLayout.addWidget(labelImage)
            labelName = QtWidgets.QLabel(name)
            labelName.setMinimumHeight(40)
            rowLayout.addWidget(labelName)
            rowLayout.addStretch(1)
            self.topRightLeaderboardLayout.addWidget(row)
        self.box.setLayout(self.topRightLeaderboardLayout)
        
    
    def makeCandle(self):
        openVal = self.y[-2] if len(self.y) > 2 else 100
        closeVal = self.y[-1] if len(self.y) > 1 else 0

        lowVal = min(openVal, closeVal) - randint(1, 10)
        if lowVal <= 0: 
            lowVal = 1
        highVal = max(openVal, closeVal) + randint(1, 10)
        
        return (self.x[-1], openVal, closeVal, lowVal, highVal)

    def makeCandles(self):
        outputData = []
        for i in range(len(self.x)):
            if i-1 == -1:
                openVal = 45
                closeVal = 55
            else:
                openVal = self.y[i-1]
                closeVal = self.y[i]

            lowVal = min(openVal, closeVal) - randint(1, 10)
            if lowVal <= 0: 
                lowVal = 1
            highVal = max(openVal, closeVal) + randint(1, 10)
            outputData.append([self.x[i], openVal, closeVal, lowVal, highVal])
        return outputData

def tickCheck(screen, stock):
    global connected
    global stocks
    global buyTable
    global competitors
    if (not connected):
        try:
            with request.urlopen(f"http://{host}:{port}/init/") as response:
                    print(f"Status Code: {response.status}")
                    if response.status == 200:
                        connected = True
                        htmlContent = response.read().decode('utf-8')
                        print(htmlContent)
                        try:
                            infoJson = json.loads(htmlContent)
                            stocks = infoJson["data"]
                            buyTable = {}
                            for stock in stocks:
                                buyTable[stock] = []
                        except:
                            print("Error in loading json.")
                    else:
                        print("Failure to connect")
        except:
            print("API REFUSED CONNECTION")
    elif screen is not None and screen.viewStock != "None":
        try:
            with request.urlopen(f"http://{host}:{port}/stockData/today/:stockName?stockName={stock}") as response:
                    print(f"Status Code: {response.status}")
                    if response.status == 200:
                        htmlContent = response.read().decode('utf-8')
                        try:
                            infoJson = json.loads(htmlContent)
                            screen.x = []
                            screen.y = []
                            screen.data = []
                            for point in infoJson["data"]:
                                screen.x.append(point[2])
                                screen.y.append(point[0])
                                screen.data.append(screen.makeCandle())
                                priceCheck = {}
                                for info in infoJson["competitors"].split(","):
                                    base = info.split(":")
                                    priceCheck[base[0]] = float(base[1])
                                competitors = dict(sorted(priceCheck.items(), key=lambda item: item[1])).keys()
                        except Exception as e:
                            print(f"Error in loading json. {e}")
                            screen.x = [1]
                            screen.y = [1]
                            screen.data = [[1,1,1,1,1]]
                    else:
                        print("Failure to connect")
                        screen.x = [1]
                        screen.y = [1]
                        screen.data = [[1,1,1,1,1]]
        except:
            print("API REFUSED CONNECTION")
            screen.x = list(range(100))  # 100 time points
            screen.y = [randint(1,100) for _ in range(100)]  # 100 data points
            screen.data = screen.makeCandles() # 100 candles 
        if hasattr(screen, 'dataLine'):
            screen.scatter.setData(screen.x, screen.y)
            screen.dataLine.setData(screen.x, screen.y)
            screen.candleItem.setData(screen.data)
            screen.setLeaderboard()
    if screen is not None and not connected:
        screen.x = list(range(100))  # 100 time points
        screen.y = [randint(1,100) for _ in range(100)]  # 100 data points
        screen.data = screen.makeCandles() # 100 candles

if __name__ == '__main__':
    import sys
    tickCheck(None, "None")
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())