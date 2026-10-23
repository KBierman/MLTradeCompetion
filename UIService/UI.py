import pyqtgraph as pg
# get everything onto pyside6
# startup is ml_project/Scripts/activate.bat
from PySide6.QtCore import QTimer, QtGui
from PyQt6 import QtGui, QtWidgets
import pyqtgraph as pg
from random import randint
import sys

# 1. Create a custom GraphicsObject for the Candlesticks
class CandlestickItem(pg.GraphicsObject):
    def __init__(self, data):
        """
        data: list or array of tuples/lists containing:
              (time/index, open, close, low, high)
        """
        super().__init__()
        self.data = data
        self.generatePicture()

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


# 2. Main Application Window setup
class MainWindow(QtWidgets.QMainWindow):
    
    def __init__(self):
        super().__init__()

        self.plot_graph = pg.PlotWidget()
        self.setCentralWidget(self.plot_graph)

        self.x = list(range(100))  # 100 time points
        self.y = [randint(0,100) for _ in range(100)]  # 100 data points
        data = [[randint(0,100) for _ in range(5)] for _ in range(100)]  # 100 candles

        self.plot_graph.setBackground('w')

        pen = pg.mkPen(color=(255, 0, 0))
        self.data_line =  self.plot_graph.plot(self.x, self.y, pen=pen)
        self.candle_item = CandlestickItem(data)
        self.plot_graph.addItem(self.candle_item)

        self.timer = QTimer()
        self.timer.setInterval(50)
        self.timer.timeout.connect(self.update_plot_data)
        self.timer.start()

    def update_plot_data(self):

        self.x = self.x[1:]  # Remove the first y element.
        self.x.append(self.x[-1] + 1)  # Add a new value 1 higher than the last.

        self.y = self.y[1:]  # Remove the first
        self.y.append( randint(0,100))  # Add a new random value.

        data = data[1:]
        data.append([randint(0,100) for _ in range(5)])

        self.data_line.setData(self.x, self.y)  # Update the data.
        self.candle_item = CandlestickItem(data)
        self.plot_graph.addItem(self.candle_item)


if __name__ == '__main__':
    import sys
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())