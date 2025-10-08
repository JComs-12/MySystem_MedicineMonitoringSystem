import sys
from PyQt5 import QtWidgets, QtGui, QtCore
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

# Borrowed from admin_logout import LogoutHandler
from admin_logout import LogoutHandler  # ✅ reuse the same logout handler

# Import the separated panels
from staff_patient import StaffPatientPanel
from staff_history import StaffHistoryPanel
from staff_medstock import StaffMedStockPanel


# 🔹 Reusable Matplotlib Canvas
class MplCanvas(FigureCanvas):
    def __init__(self, width=5, height=4, dpi=100):
        self.fig = Figure(figsize=(width, height), dpi=dpi)
        self.ax = self.fig.add_subplot(111)
        super().__init__(self.fig)


class StaffDashboard(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Staff Dashboard")
        self.resize(1500, 750)

        # ================= Main Layout =================
        main_layout = QtWidgets.QHBoxLayout(self)

        # ================= Sidebar =================
        sidebar = QtWidgets.QFrame()
        sidebar.setStyleSheet("background-color: firebrick; border-radius: 10px;")
        sidebar.setFixedWidth(260)

        sidebar_layout = QtWidgets.QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(20, 30, 20, 30)
        sidebar_layout.setSpacing(30)

        # ====== Circular Logo ======
        logo = QtWidgets.QLabel()
        pixmap = QtGui.QPixmap("logo.jpg").scaled(
            150, 150,
            QtCore.Qt.KeepAspectRatio,
            QtCore.Qt.SmoothTransformation
        )

        # circular mask
        mask = QtGui.QBitmap(pixmap.size())
        mask.fill(QtCore.Qt.color0)
        painter = QtGui.QPainter(mask)
        painter.setRenderHint(QtGui.QPainter.Antialiasing)
        painter.setBrush(QtCore.Qt.color1)
        painter.drawEllipse(0, 0, pixmap.width(), pixmap.height())
        painter.end()
        pixmap.setMask(mask)

        logo.setPixmap(pixmap)
        logo.setAlignment(QtCore.Qt.AlignCenter)
        sidebar_layout.addWidget(logo)
        sidebar_layout.addSpacing(20)

        # ====== Sidebar Buttons ======
        btn_dashboard = QtWidgets.QPushButton("Dashboard")
        btn_patients = QtWidgets.QPushButton("Patients")
        btn_history = QtWidgets.QPushButton("History")
        btn_medstock = QtWidgets.QPushButton("Med Stock")
        btn_logout = QtWidgets.QPushButton("Log-out")

        for btn in [btn_dashboard, btn_patients, btn_history, btn_medstock, btn_logout]:
            btn.setFixedHeight(50)
            btn.setFont(QtGui.QFont("Serif", 16, QtGui.QFont.Bold))
            btn.setStyleSheet("""
                QPushButton {
                    background-color: lightgray;
                    border-radius: 8px;
                }
                QPushButton:hover {
                    background-color: silver;
                }
            """)
            sidebar_layout.addWidget(btn)

        sidebar_layout.addStretch(0)



        # ================= Stacked Main Content =================
        self.stack = QtWidgets.QStackedWidget()

        # -------- Dashboard Page (Charts) --------
        dashboard_page = QtWidgets.QFrame()
        dashboard_layout = QtWidgets.QHBoxLayout(dashboard_page)
        dashboard_layout.setContentsMargins(20, 20, 20, 20)

        # Bar Chart - Medicine Stock
        bar_canvas = MplCanvas(width=4, height=4, dpi=100)
        medicines = ["Paracetamol", "Ibuprofen", "Amoxicillin", "Vitamin C", "Cetirizine"]
        stock = [50, 30, 15, 60, 40]
        bar_canvas.ax.bar(medicines, stock, color="skyblue")
        bar_canvas.ax.set_title("Medicine Stock Levels", fontsize=14, fontweight="bold")
        bar_canvas.ax.set_ylabel("Quantity")
        bar_canvas.ax.set_xticklabels(medicines, rotation=30, ha="right")

        # Pie Chart - Patient Distribution (dummy for now)
        pie_canvas = MplCanvas(width=4, height=4, dpi=100)
        categories = ["Children", "Adults", "Seniors"]
        values = [20, 45, 35]
        pie_canvas.ax.pie(values, labels=categories, autopct="%1.1f%%", startangle=90)
        pie_canvas.ax.set_title("Patient Distribution", fontsize=14, fontweight="bold")

        dashboard_layout.addWidget(bar_canvas, 1)
        dashboard_layout.addWidget(pie_canvas, 1)

        # -------- Patients Page --------
        patients_page = StaffPatientPanel()

        # -------- History Page --------
        history_page = StaffHistoryPanel()
        btn_history.clicked.connect(lambda: self.stack.setCurrentIndex(2))

        # -------- Medicine Stock Page --------
        medstock_page = StaffMedStockPanel()
        btn_medstock.clicked.connect(lambda: self.stack.setCurrentIndex(3))

        # Add to stack
        self.stack.addWidget(dashboard_page)  # index 0
        self.stack.addWidget(patients_page)   # index 1
        self.stack.addWidget(history_page)    # index 2
        self.stack.addWidget(medstock_page)   # index 3

        # ================= Put Together =================
        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.stack, 1)

        # ✅ Connect buttons
        btn_dashboard.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        btn_patients.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        btn_history.clicked.connect(lambda: self.stack.setCurrentIndex(2))
        btn_medstock.clicked.connect(lambda: self.stack.setCurrentIndex(3))
        btn_logout.clicked.connect(self.handle_logout)

    def handle_logout(self):
        """Ask confirmation, then reopen login window and close dashboard."""
        if not LogoutHandler.confirm_logout(self):
            return

        try:
            from Main import LoginWindow
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error", f"Cannot open login window: {e}")
            return

        self.login_window = LoginWindow()
        self.login_window.show()
        self.close()


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    dashboard = StaffDashboard()
    dashboard.show()
    sys.exit(app.exec_())