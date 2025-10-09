import sys
from PyQt5 import QtWidgets, QtGui, QtCore
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from admin_logout import LogoutHandler
from staff_history import StaffHistoryPanel
from staff_medstock import StaffMedStockPanel

class MplCanvas(FigureCanvas):
    def __init__(self, width=5, height=4, dpi=100):
        self.fig = Figure(figsize=(width, height), dpi=dpi)
        self.ax = self.fig.add_subplot(111)
        super().__init__(self.fig)

class StaffDashboard(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Staff Dashboard")
        self.resize(1600, 750)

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

        if pixmap.isNull():
            pixmap = QtGui.QPixmap(150, 150)
            pixmap.fill(QtGui.QColor("gray"))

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

        # ====== Buttons ======
        btn_dashboard = QtWidgets.QPushButton("Dashboard")
        btn_history = QtWidgets.QPushButton("History")
        btn_medstock = QtWidgets.QPushButton("Medicine Stock")
        btn_logout = QtWidgets.QPushButton("Logout")

        for btn in [btn_dashboard, btn_history, btn_medstock, btn_logout]:
            btn.setFont(QtGui.QFont("Serif", 12, QtGui.QFont.Bold))
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #e3e3e3;
                    border-radius: 8px;
                    padding: 8px;
                    text-align: left;
                    padding-left: 20px;
                }
                QPushButton:hover {
                    background-color: #cfcfcf;
                }
            """)
            sidebar_layout.addWidget(btn)

        sidebar_layout.addStretch()

        # ================= Stack Widget =================
        self.stack = QtWidgets.QStackedWidget()

        # -------- Dashboard Page --------
        dashboard_page = QtWidgets.QWidget()
        dashboard_layout = QtWidgets.QHBoxLayout(dashboard_page)

        try:
            # Bar Chart
            bar_canvas = MplCanvas(width=4, height=4, dpi=100)
            categories = ["Active", "Discharged", "Observation"]
            values = [20, 45, 35]
            bar_canvas.ax.bar(categories, values, color=["pink", "yellow", "brown"])
            bar_canvas.ax.set_title("Patient Status", fontsize=14, fontweight="bold")

            # Pie Chart
            pie_canvas = MplCanvas(width=4, height=4, dpi=100)
            pie_canvas.ax.pie(values, labels=categories, autopct="%1.1f%%", startangle=90, colors=["pink", "yellow", "brown"])
            pie_canvas.ax.set_title("Patient Distribution", fontsize=14, fontweight="bold")

            dashboard_layout.addWidget(bar_canvas, 1)
            dashboard_layout.addWidget(pie_canvas, 1)
        except Exception as e:
            QtWidgets.QMessageBox.warning(self, "Chart Error", f"Failed to render charts: {e}")
            dashboard_layout.addWidget(QtWidgets.QLabel("Chart rendering failed"))

        # -------- Other Pages --------
        try:
            history_page = StaffHistoryPanel()
            medstock_page = StaffMedStockPanel()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Initialization Error", f"Failed to load panels: {e}")
            return

        # Add to stack
        self.stack.addWidget(dashboard_page)  # index 0
        self.stack.addWidget(history_page)    # index 1
        self.stack.addWidget(medstock_page)   # index 2

        # ================= Put Together =================
        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.stack, 1)

        # ================= Connect Buttons =================
        btn_dashboard.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        btn_history.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        btn_medstock.clicked.connect(lambda: self.stack.setCurrentIndex(2))
        btn_logout.clicked.connect(self.handle_logout)

    def handle_logout(self):
        """Ask confirmation, then reopen login window and close dashboard."""
        if not LogoutHandler.confirm_logout(self):
            return

        try:
            from Main import LoginWindow
            self.login_window = LoginWindow()
            self.login_window.show()
            self.close()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error", f"Cannot open login window: {e}")

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    dashboard = StaffDashboard()
    dashboard.show()
    sys.exit(app.exec_())
