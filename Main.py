import csv
import os
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QSlider,
    QDoubleSpinBox,
    QComboBox,
    QCheckBox,
    QFileDialog,
)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class Body:
    def __init__(self, mass, heat_cap, temp):
        self.mass = mass
        self.heat_cap = heat_cap
        self.temp = temp

    def add_heat(self, q):
        self.temp = self.temp + q / (self.mass * self.heat_cap)
        return self.temp


class AboutWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("About - Heat Transfer")
        self.setObjectName("aboutWindow")
        self.resize(460, 440)
        self.setupUI()

    def setupUI(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(10)

        title = QLabel("About - Heat Transfer")
        title.setObjectName("titleLabel")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        self.image_label = QLabel()
        self.image_label.setObjectName("aboutImage")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.load_image()
        layout.addWidget(self.image_label, alignment=Qt.AlignCenter)

        name_label = QLabel("נואל חנוכייב (Noel Hanukayev)")
        name_label.setObjectName("aboutText")
        name_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(name_label)

        links_label = QLabel(
            '<a href="https://www.linkedin.com/in/noel-hanukayev-07b19831b/">LinkedIn</a>'
            "  |  "
            '<a href="https://github.com/noel17026-max/exe5">GitHub</a>'
        )
        links_label.setObjectName("aboutLinks")
        links_label.setAlignment(Qt.AlignCenter)
        links_label.setOpenExternalLinks(True)
        layout.addWidget(links_label)

        layout.addStretch()

        close_btn = QPushButton("Close")
        close_btn.setFixedSize(100, 32)
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn, alignment=Qt.AlignCenter)

    def load_image(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        for filename in ("about.png", "about.png.png", "about.jpg", "about.jpeg"):
            path = os.path.join(base_dir, filename)
            if os.path.exists(path):
                pixmap = QPixmap(path)
                if not pixmap.isNull():
                    self.image_label.setPixmap(
                        pixmap.scaled(260, 230, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                    )
                    return
        self.image_label.setText("Image not found")


class GraphWindow(QDialog):
    def __init__(self, main_window):
        super().__init__(main_window)
        self.main_window = main_window
        self.setWindowTitle("Graph Window - Heat Transfer")
        self.setObjectName("graphWindow")
        self.resize(720, 450)
        self.setupUI()

    def setupUI(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(16)

        self.fig = Figure(facecolor="#ffffff")
        self.canvas = FigureCanvas(self.fig)
        self.ax = self.fig.add_subplot(111)
        self.ax.set_xlabel("Time (s)")
        self.ax.set_ylabel("Temperature (°C)")
        self.ax.set_title("Temperature vs Time")
        self.ax.grid(True, linestyle="--", alpha=0.4)
        self.fig.subplots_adjust(left=0.14, right=0.95, top=0.90, bottom=0.14)

        main_layout.addWidget(self.canvas, stretch=3)

        controls_layout = QVBoxLayout()
        controls_layout.setSpacing(10)

        body_label = QLabel("Select Body:")
        body_label.setObjectName("condLabel")
        controls_layout.addWidget(body_label)

        self.body_combo = QComboBox()
        self.body_combo.addItem("Body 1")
        self.body_combo.addItem("Body 2")
        self.body_combo.addItem("Both")
        self.body_combo.setFixedHeight(34)
        controls_layout.addWidget(self.body_combo)

        controls_layout.addSpacing(6)

        self.draw_btn = QPushButton("Draw")
        self.draw_btn.setObjectName("drawBtn")
        self.draw_btn.setFixedHeight(36)
        self.draw_btn.clicked.connect(self.draw_graph)

        self.clear_btn = QPushButton("Clear")
        self.clear_btn.setObjectName("clearBtn")
        self.clear_btn.setFixedHeight(36)
        self.clear_btn.clicked.connect(self.clear_graph)

        self.export_btn = QPushButton("Export to CSV")
        self.export_btn.setObjectName("exportBtn")
        self.export_btn.setFixedHeight(36)
        self.export_btn.clicked.connect(self.export_csv)

        controls_layout.addWidget(self.draw_btn)
        controls_layout.addWidget(self.clear_btn)
        controls_layout.addWidget(self.export_btn)
        controls_layout.addStretch()

        main_layout.addLayout(controls_layout, stretch=1)

    def temp_to_rgb(self, temp):
        ratio = max(0.0, min(1.0, temp / 200.0))
        return (ratio, 0.0, 1.0 - ratio)

    def plot_colored_line(self, times, temps, name, y_offset=0.0):
        if len(times) == 0:
            return

        for i in range(len(times) - 1):
            c = self.temp_to_rgb(temps[i])
            self.ax.plot(times[i : i + 2], temps[i : i + 2], color=c, linewidth=2.2)

        idx = min(2, len(times) - 1)
        label_color = self.temp_to_rgb(temps[idx])
        self.ax.text(
            times[idx],
            temps[idx] + y_offset,
            name,
            color=label_color,
            fontsize=9,
            fontweight="bold",
            ha="left",
            va="center",
        )

    def draw_graph(self):
        times = self.main_window.time_history
        t1_vals = self.main_window.body1_temp_history
        t2_vals = self.main_window.body2_temp_history
        choice = self.body_combo.currentText()

        if len(times) == 0:
            return

        self.ax.clear()

        if choice == "Body 1":
            self.plot_colored_line(times, t1_vals, "Body 1", y_offset=-10)
        elif choice == "Body 2":
            self.plot_colored_line(times, t2_vals, "Body 2", y_offset=10)
        else:
            self.plot_colored_line(times, t1_vals, "Body 1", y_offset=-10)
            self.plot_colored_line(times, t2_vals, "Body 2", y_offset=10)

        self.ax.set_xlabel("Time (s)")
        self.ax.set_ylabel("Temperature (°C)")
        self.ax.set_title("Temperature vs Time")
        self.ax.grid(True, linestyle="--", alpha=0.4)
        self.canvas.draw()

    def clear_graph(self):
        self.ax.clear()
        self.ax.set_xlabel("Time (s)")
        self.ax.set_ylabel("Temperature (°C)")
        self.ax.set_title("Temperature vs Time")
        self.ax.grid(True, linestyle="--", alpha=0.4)
        self.canvas.draw()

    def export_csv(self):
        times = self.main_window.time_history
        t1_vals = self.main_window.body1_temp_history
        t2_vals = self.main_window.body2_temp_history

        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export to CSV", "heat_transfer_data.csv", "CSV Files (*.csv)"
        )
        if file_path:
            with open(file_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["Time (s)", "Body 1 Temp (°C)", "Body 2 Temp (°C)"])
                for i in range(len(times)):
                    writer.writerow([times[i], t1_vals[i], t2_vals[i]])

            if os.path.exists(file_path) and hasattr(os, "startfile"):
                os.startfile(file_path)


class HeatTransfer(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Heat Transfer Simulation")
        self.resize(720, 450)

        self.body1_temp = 200.0
        self.body2_temp = 0.0
        self.about_dialog = None
        self.graph_dialog = None

        self.body1 = None
        self.body2 = None
        self.dt = 0.1
        self.sim_time = 0.0

        self.time_history = []
        self.body1_temp_history = []
        self.body2_temp_history = []

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.timer_method)

        self.setupUI()

    def setupUI(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(18, 14, 18, 14)
        main_layout.setSpacing(10)

        title = QLabel("Heat Transfer")
        title.setObjectName("titleLabel")
        main_layout.addWidget(title)

        materials_layout = QHBoxLayout()
        materials_layout.setAlignment(Qt.AlignCenter)

        mat_label = QLabel("Material:")
        mat_label.setObjectName("condLabel")

        self.copper_btn = QPushButton("Copper")
        self.copper_btn.setObjectName("matBtn")
        self.copper_btn.clicked.connect(self.select_copper)

        self.aluminum_btn = QPushButton("Aluminum")
        self.aluminum_btn.setObjectName("matBtn")
        self.aluminum_btn.clicked.connect(self.select_aluminum)

        self.steel_btn = QPushButton("Steel")
        self.steel_btn.setObjectName("matBtn")
        self.steel_btn.clicked.connect(self.select_steel)

        materials_layout.addWidget(mat_label)
        materials_layout.addSpacing(8)
        materials_layout.addWidget(self.copper_btn)
        materials_layout.addWidget(self.aluminum_btn)
        materials_layout.addWidget(self.steel_btn)
        main_layout.addLayout(materials_layout)

        top_layout = QHBoxLayout()
        top_layout.setAlignment(Qt.AlignCenter)
        top_layout.setSpacing(0)

        self.slider1 = QSlider(Qt.Vertical)
        self.slider1.setRange(0, 200)
        self.slider1.setValue(int(self.body1_temp))
        self.slider1.setMinimumHeight(165)
        self.slider1.valueChanged.connect(self.left_temperature_changed)

        self.body1_box = QLabel()
        self.body1_box.setObjectName("body1Box")
        self.body1_box.setFixedSize(130, 165)
        self.body1_box.setAlignment(Qt.AlignCenter)

        mid_layout = QVBoxLayout()
        mid_layout.setAlignment(Qt.AlignCenter)
        mid_layout.setSpacing(0)

        cond_label = QLabel("Conductivity")
        cond_label.setObjectName("condLabel")
        cond_label.setAlignment(Qt.AlignCenter)

        self.cond_box = QDoubleSpinBox()
        self.cond_box.setRange(0.01, 100.0)
        self.cond_box.setValue(1.0)
        self.cond_box.setSuffix(" J/s*C")
        self.cond_box.setFixedWidth(135)
        self.cond_box.valueChanged.connect(self.update_visuals)

        self.rod_bar = QLabel()
        self.rod_bar.setObjectName("rodBar")
        self.rod_bar.setFixedSize(185, 26)
        self.rod_bar.setAlignment(Qt.AlignCenter)

        self.rate_label = QLabel("Rate: 0.0 J/s")
        self.rate_label.setObjectName("rateLabel")
        self.rate_label.setAlignment(Qt.AlignCenter)

        mid_layout.addWidget(cond_label)
        mid_layout.addSpacing(5)
        mid_layout.addWidget(self.cond_box, alignment=Qt.AlignCenter)
        mid_layout.addSpacing(18)
        mid_layout.addWidget(self.rod_bar)
        mid_layout.addSpacing(6)
        mid_layout.addWidget(self.rate_label)

        self.body2_box = QLabel()
        self.body2_box.setObjectName("body2Box")
        self.body2_box.setFixedSize(130, 165)
        self.body2_box.setAlignment(Qt.AlignCenter)

        self.slider2 = QSlider(Qt.Vertical)
        self.slider2.setRange(0, 200)
        self.slider2.setValue(int(self.body2_temp))
        self.slider2.setMinimumHeight(165)
        self.slider2.valueChanged.connect(self.right_temperature_changed)

        top_layout.addWidget(self.slider1)
        top_layout.addSpacing(12)
        top_layout.addWidget(self.body1_box)
        top_layout.addLayout(mid_layout)
        top_layout.addWidget(self.body2_box)
        top_layout.addSpacing(12)
        top_layout.addWidget(self.slider2)
        main_layout.addLayout(top_layout)

        main_layout.addSpacing(8)

        data_layout = QHBoxLayout()
        data_layout.setAlignment(Qt.AlignCenter)

        grid1 = QGridLayout()
        grid1.setHorizontalSpacing(8)
        grid1.setVerticalSpacing(8)

        self.mass1_box = QDoubleSpinBox()
        self.mass1_box.setRange(0.1, 1000.0)
        self.mass1_box.setValue(10.0)
        self.mass1_box.setSuffix(" kg")
        self.mass1_box.setFixedWidth(140)

        self.hcap1_box = QDoubleSpinBox()
        self.hcap1_box.setRange(0.01, 100.0)
        self.hcap1_box.setValue(0.4)
        self.hcap1_box.setSuffix(" J/kg*C")
        self.hcap1_box.setFixedWidth(140)

        grid1.addWidget(QLabel("Mass"), 0, 0)
        grid1.addWidget(self.mass1_box, 0, 1)
        grid1.addWidget(QLabel("H. Cap."), 1, 0)
        grid1.addWidget(self.hcap1_box, 1, 1)

        center_btns = QVBoxLayout()
        center_btns.setAlignment(Qt.AlignCenter)
        self.start_btn = QPushButton("Start")
        self.start_btn.setObjectName("startBtn")
        self.start_btn.setCheckable(True)
        self.start_btn.setFixedSize(115, 34)
        self.start_btn.clicked.connect(self.start_stop_button_method)

        self.graphs_btn = QPushButton("Graphs")
        self.graphs_btn.setObjectName("graphsBtn")
        self.graphs_btn.setFixedSize(115, 34)
        self.graphs_btn.clicked.connect(self.open_graphs)

        self.auto_stop_box = QCheckBox("Auto Stop")
        self.auto_stop_box.setChecked(True)

        center_btns.addWidget(self.start_btn)
        center_btns.addSpacing(6)
        center_btns.addWidget(self.graphs_btn)
        center_btns.addSpacing(4)
        center_btns.addWidget(self.auto_stop_box, alignment=Qt.AlignCenter)

        grid2 = QGridLayout()
        grid2.setHorizontalSpacing(8)
        grid2.setVerticalSpacing(8)

        self.mass2_box = QDoubleSpinBox()
        self.mass2_box.setRange(0.1, 1000.0)
        self.mass2_box.setValue(10.0)
        self.mass2_box.setSuffix(" kg")
        self.mass2_box.setFixedWidth(140)

        self.hcap2_box = QDoubleSpinBox()
        self.hcap2_box.setRange(0.01, 100.0)
        self.hcap2_box.setValue(0.4)
        self.hcap2_box.setSuffix(" J/kg*C")
        self.hcap2_box.setFixedWidth(140)

        grid2.addWidget(QLabel("Mass"), 0, 0)
        grid2.addWidget(self.mass2_box, 0, 1)
        grid2.addWidget(QLabel("H. Cap."), 1, 0)
        grid2.addWidget(self.hcap2_box, 1, 1)

        data_layout.addLayout(grid1)
        data_layout.addSpacing(24)
        data_layout.addLayout(center_btns)
        data_layout.addSpacing(24)
        data_layout.addLayout(grid2)
        main_layout.addLayout(data_layout)

        bottom_layout = QHBoxLayout()
        bottom_layout.addStretch()
        self.about_btn = QPushButton("About")
        self.about_btn.setObjectName("aboutBtn")
        self.about_btn.setFixedSize(95, 30)
        self.about_btn.clicked.connect(self.open_about)
        bottom_layout.addWidget(self.about_btn)
        main_layout.addLayout(bottom_layout)

        self.update_visuals()

    def left_temperature_changed(self):
        self.body1_temp = float(self.slider1.value())
        self.update_visuals()

    def right_temperature_changed(self):
        self.body2_box_update()

    def body2_box_update(self):
        self.body2_temp = float(self.slider2.value())
        self.update_visuals()

    def start_stop_button_method(self):
        if self.start_btn.isChecked():
            self.start_btn.setText("Stop")
            self.body1 = Body(
                self.mass1_box.value(),
                self.hcap1_box.value(),
                float(self.slider1.value()),
            )
            self.body2 = Body(
                self.mass2_box.value(),
                self.hcap2_box.value(),
                float(self.slider2.value()),
            )
            self.sim_time = 0.0
            self.time_history = [0.0]
            self.body1_temp_history = [self.body1.temp]
            self.body2_temp_history = [self.body2.temp]
            self.timer.start(100)
        else:
            self.start_btn.setText("Start")
            self.timer.stop()

    def timer_method(self):
        k = self.cond_box.value()
        q1 = -k * (self.body1.temp - self.body2.temp) * self.dt
        q2 = k * (self.body1.temp - self.body2.temp) * self.dt

        t1 = self.body1.add_heat(q1)
        t2 = self.body2.add_heat(q2)

        self.body1_temp = t1
        self.body2_temp = t2
        self.sim_time += self.dt

        self.time_history.append(self.sim_time)
        self.body1_temp_history.append(t1)
        self.body2_temp_history.append(t2)

        self.slider1.blockSignals(True)
        self.slider2.blockSignals(True)
        self.slider1.setValue(int(t1))
        self.slider2.setValue(int(t2))
        self.slider1.blockSignals(False)
        self.slider2.blockSignals(False)

        self.update_visuals()

        if self.auto_stop_box.isChecked() and abs(t1 - t2) < 0.2:
            self.timer.stop()
            self.start_btn.setChecked(False)
            self.start_btn.setText("Start")

    def open_about(self):
        if self.about_dialog is None:
            self.about_dialog = AboutWindow(self)
        self.about_dialog.show()
        self.about_dialog.raise_()
        self.about_dialog.activateWindow()

    def open_graphs(self):
        if self.graph_dialog is None:
            self.graph_dialog = GraphWindow(self)
        self.graph_dialog.show()
        self.graph_dialog.raise_()
        self.graph_dialog.activateWindow()

    def select_copper(self):
        self.set_material(4.0, 0.39)

    def select_aluminum(self):
        self.set_material(2.4, 0.90)

    def select_steel(self):
        self.set_material(0.5, 0.49)

    def set_material(self, conductivity, heat_capacity):
        self.cond_box.setValue(conductivity)
        self.hcap1_box.setValue(heat_capacity)
        self.hcap2_box.setValue(heat_capacity)
        self.update_visuals()

    def get_temp_color(self, temp):
        ratio = max(0.0, min(1.0, temp / 200.0))
        red = int(ratio * 255)
        green = 0
        blue = int((1.0 - ratio) * 255)
        return f"rgb({red}, {green}, {blue})"

    def update_visuals(self):
        t1 = self.body1_temp
        t2 = self.body2_temp

        c1 = self.get_temp_color(t1)
        c2 = self.get_temp_color(t2)

        self.body1_box.setText(f"{t1:.1f}°C")
        self.body1_box.setStyleSheet(
            f"background-color: {c1}; color: #ffffff; font-size: 20px; font-weight: bold; "
            f"border: 2px solid #94a3b8; border-radius: 10px;"
        )

        self.body2_box.setText(f"{t2:.1f}°C")
        self.body2_box.setStyleSheet(
            f"background-color: {c2}; color: #ffffff; font-size: 20px; font-weight: bold; "
            f"border: 2px solid #94a3b8; border-radius: 10px;"
        )

        rate = self.cond_box.value() * abs(t1 - t2)
        self.rate_label.setText(f"Rate: {rate:.1f} J/s")

        if t1 > t2:
            self.rod_bar.setText("→")
        elif t2 > t1:
            self.rod_bar.setText("←")
        else:
            self.rod_bar.setText("=")


if __name__ == "__main__":
    app = QApplication([])
    try:
        with open("style.qss", "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    except FileNotFoundError:
        pass

    window = HeatTransfer()
    window.show()
    app.exec()