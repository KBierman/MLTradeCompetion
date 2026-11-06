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
        bullish_pen = pg.mkPen('g')
        bullish_brush = pg.mkBrush('g')
        bearish_pen = pg.mkPen('r')
        bearish_brush = pg.mkBrush('r')
        
        # Width of the candle body (adjust based on your x-axis scale)
        w = 0.3  

        for x, open_val, close_val, low_val, high_val in self.data:
            if open_val < close_val:
                p.setPen(bullish_pen)
                p.setBrush(bullish_brush)
            else:
                p.setPen(bearish_pen)
                p.setBrush(bearish_brush)
            
            # Draw the wick (low to high)
            p.drawLine(QtCore.QPointF(x, low_val), QtCore.QPointF(x, high_val))
            
            # Draw the body (open to close)
            p.drawRect(QtCore.QRectF(x - w, open_val, w * 2, close_val - open_val))
            
        p.end()

    def paint(self, p, *args):
        p.drawPicture(0, 0, self.picture)

    def boundingRect(self):
        # Required by PyQtGraph to know the redraw boundaries
        return QtCore.QRectF(self.picture.boundingRect())

class MainWindow(QtWidgets.QMainWindow):
    viewStock = ""
    name = ""
    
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


        central_widget = QtWidgets.QWidget()
        self.stackedContainer.addWidget(central_widget)
        self.setCentralWidget(self.stackedContainer)
        mainLayout = QtWidgets.QVBoxLayout()

        # top half
        topLayout = QtWidgets.QHBoxLayout()

        # top left is the stock candle view and selection buttons
        topLeftLayout = QtWidgets.QVBoxLayout()
        topLeftLayout.setContentsMargins(10, 0, 20, 20)

        self.scroll_area = QtWidgets.QScrollArea(self)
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

        self.scroll_area.setHorizontalScrollBarPolicy(
            QtCore.Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        self.scroll_area.setVerticalScrollBarPolicy(
            QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.scroll_area.setWidget(self.stockbox)

        topLeftLayout.addWidget(self.scroll_area)

        self.plot_graph = pg.PlotWidget()
        self.plot_graph.setLabel('left', 'Current Share Price', units='USD')
        self.plot_graph.setLabel('bottom', 'Time', units='s')

        try:
            with request.urlopen(f"http://{host}:{port}/stockData/today/:stockName?stockName={stock}") as response:
                    print(f"Status Code: {response.status}")
                    if response.status == 200:
                        htmlContent = response.read().decode('utf-8')
                        print(htmlContent)
                        try:
                            infoJson = json.loads(htmlContent)
                            self.x = []
                            self.y = []
                            self.data = []
                            for point in infoJson["data"]:
                                self.x.append(point[0])
                                self.y.append(point[2])
                                self.data.append(self.make_candle())
                        except:
                            print("Error in loading json.")
                            self.x = [1]
                            self.y = [1]
                            self.data = [[1,1,1,1,1]]
                    else:
                        print("Failure to connect")
                        self.x = [1]
                        self.y = [1]
                        self.data = [[1,1,1,1,1]]
        except:
            print("API REFUSED CONNECTION")
            self.x = list(range(100))  # 100 time points
            self.y = [randint(1,100) for _ in range(100)]  # 100 data points
            self.data = self.make_candles() # 100 candles

        self.plot_graph.setBackground('w')

        pen = pg.mkPen(color=(255, 0, 0))
        self.data_line =  self.plot_graph.plot(self.x, self.y, pen=pen)
        self.candle_item = CandlestickItem(self.data)
        self.plot_graph.addItem(self.candle_item)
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
        self.plot_graph.addItem(self.scatter)

        topLeftLayout.addWidget(self.plot_graph)
        self.timer = QtCore.QTimer()
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self.update_plot_data)


        topLayout.addLayout(topLeftLayout)

        # top right is the leaderboard (pulled from server or lp?)
        self.label = QtWidgets.QLabel("Leaderboard")
        self.label.setMinimumHeight(40)
        self.label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        topRightLayout.addWidget(self.label)

        self.box = QtWidgets.QWidget()
        self.box.setBaseSize(400,900)
        topRightLeaderboardLayout = QtWidgets.QVBoxLayout(self.box)

        for i in range(len(competitors)):
            row = QtWidgets.QWidget()
            row.setMinimumWidth(200)
            row.setMinimumHeight(30)
            rowLayout = QtWidgets.QHBoxLayout(row)
            labelIndex = QtWidgets.QLabel(str(i))
            labelIndex.setMinimumHeight(40)
            labelIndex.setMinimumWidth(20)
            rowLayout.addWidget(labelIndex)
            labelImage = QtWidgets.QLabel("TBD")
            labelImage.setMinimumHeight(40)
            rowLayout.addWidget(labelImage)
            labelName = QtWidgets.QLabel(competitors[i])
            labelName.setMinimumHeight(40)
            rowLayout.addWidget(labelName)
            rowLayout.addStretch(1)
            topRightLeaderboardLayout.addWidget(row)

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
        self.orderTable.setColumnWidth(0, 300)
        self.orderTable.setColumnWidth(1, 100)
        self.orderTable.setColumnWidth(2, 160)
        self.orderTable.setItem(1,0,QtWidgets.QTableWidgetItem("Total"))
        self.orderTable.setItem(1,1,QtWidgets.QTableWidgetItem("0"))
        self.orderTable.setItem(1,2,QtWidgets.QTableWidgetItem("0"))
        bottomRightLayout.addWidget(self.orderTable)
        bottomLayout.addLayout(bottomRightLayout)
        bottomLayout.addStretch(1)

        mainLayout.addLayout(bottomLayout)
        central_widget.setLayout(mainLayout)

        self.timer.start()

    def verifyName(self):
        if self.accountInput.text != "":
            self.stackedContainer.setCurrentIndex(1)
            self.name = self.accountInput.text()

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
                        else:
                            print("Failure to connect")
            except:
                print("API REFUSED CONNECTION")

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
                    else:
                        print("Failure to connect")
            except:
                print("API REFUSED CONNECTION")

    def setButtonDown(self, name):
        widgets = self.stockbox.findChildren(QtWidgets.QPushButton)
        for widg in widgets:
            widg.setDisabled(widg.text() == name)

    def make_candle(self):
        open_val = self.y[-2] if len(self.y) > 2 else 100
        close_val = self.y[-1] if len(self.y) > 1 else 0

        low_val = min(open_val, close_val) - randint(1, 10)
        if low_val <= 0: 
            low_val = 1
        high_val = max(open_val, close_val) + randint(1, 10)
        
        return (self.x[-1], open_val, close_val, low_val, high_val)

    def make_candles(self):
        outputData = []
        for i in range(len(self.x)):
            if i-1 == -1:
                open_val = 45
                close_val = 55
            else:
                open_val = self.y[i-1]
                close_val = self.y[i]

            low_val = min(open_val, close_val) - randint(1, 10)
            if low_val <= 0: 
                low_val = 1
            high_val = max(open_val, close_val) + randint(1, 10)
            outputData.append([self.x[i], open_val, close_val, low_val, high_val])
        return outputData

# name: [value, price, time]

    def update_plot_data(self):
        if self.viewStock != "None":
            try:
                with request.urlopen(f"http://{host}:{port}/stockData/today/:stockName?stockName={self.viewStock}") as response:
                        print(f"Status Code: {response.status}")
                        if response.status == 200:
                            htmlContent = response.read().decode('utf-8')
                            try:
                                infoJson = json.loads(htmlContent)
                                self.x = []
                                self.y = []
                                self.data = []
                                for point in infoJson["data"]:
                                    self.x.append(point[2])
                                    self.y.append(point[0])
                                    self.data.append(self.make_candle())
                            except Exception as e:
                                print(f"Error in loading json. {e}")
                                self.x = [1]
                                self.y = [1]
                                self.data = [[1,1,1,1,1]]
                        else:
                            print("Failure to connect")
                            self.x = [1]
                            self.y = [1]
                            self.data = [[1,1,1,1,1]]
            except:
                print("API REFUSED CONNECTION")
                self.x = list(range(100))  # 100 time points
                self.y = [randint(1,100) for _ in range(100)]  # 100 data points
                self.data = self.make_candles() # 100 candles  
            finally:
                self.scatter.setData(self.x, self.y)
                self.data_line.setData(self.x, self.y)
                self.candle_item.setData(self.data)

if __name__ == '__main__':
    import sys
    # check if the api is up otherwise err
    try:
        with request.urlopen(f"http://{host}:{port}/init/") as response:
                print(f"Status Code: {response.status}")
                if response.status == 200:
                    htmlContent = response.read().decode('utf-8')
                    print(htmlContent)
                    try:
                        infoJson = json.loads(htmlContent)
                        stocks = infoJson["data"]
                    except:
                        print("Error in loading json.")
                else:
                    print("Failure to connect")
    except:
        print("API REFUSED CONNECTION")
    # set current view to first stock and get all previous data
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())