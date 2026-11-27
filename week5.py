from PySide6.QtWidgets import QApplication, QWidget, QLabel, QPushButton
from PySide6.QtCore import QTimer


class StopwatchWindow(QWidget):

    def __init__(self):
        super().__init__()
        self.seconds = 0
        self.initUI()

    def initUI(self):
        self.setWindowTitle("Stopwatch")
        self.setGeometry(100, 100, 400, 150)

        self.time_label = QLabel("0", self)
        self.time_label.setGeometry(30, 20, 200, 30)

        self.start_button = QPushButton("Start", self)
        self.start_button.setGeometry(30, 70, 100, 40)
        self.start_button.clicked.connect(self.start_clicked)

        self.stop_button = QPushButton("Stop", self)
        self.stop_button.setGeometry(150, 70, 100, 40)
        self.stop_button.clicked.connect(self.stop_clicked)

        self.reset_button = QPushButton("Reset", self)
        self.reset_button.setGeometry(270, 70, 100, 40)
        self.reset_button.clicked.connect(self.reset_clicked)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.timer_tick)

    def timer_tick(self):
        self.seconds = self.seconds + 1
        self.time_label.setText(str(self.seconds))

    def start_clicked(self):
        self.timer.start(1000)

    def stop_clicked(self):
        self.timer.stop()

    def reset_clicked(self):
        self.seconds = 0
        self.time_label.setText("0")


if __name__ == "__main__":
    app = QApplication()
    window = StopwatchWindow()
    window.show()
    app.exec()