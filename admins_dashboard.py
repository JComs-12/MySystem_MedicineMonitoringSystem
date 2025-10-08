import sys
from PyQt5 import QtWidgets, QtGui, QtCore
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from admin_logout import LogoutHandler
from admin_staffcontrol import AdminStaffControl   # ✅ staff control panel
from Admin_inventory import AdminInventory         # ✅ inventory panel
from admin_report import AdminReport               # ✅ report panel


# Custom widget to hold matplotlib charts
class MplCanvas(FigureCanvas):
    def __init__(self, width=5, height=4, dpi=100):
        self.fig = Figure(figsize=(width, height), dpi=100)
        self.ax = self.fig.add_subplot(111)
        super().__init__(self.fig)


class AdminDashboard(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Admin Dashboard")
        self.resize(1500, 700)
        self.login_window = None  # reference when reopening login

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
        pixmap = QtGui.QPixmap("logo.jpg")

        # fallback if missing
        if pixmap.isNull():
            pixmap = QtGui.QPixmap(150, 150)
            pixmap.fill(QtGui.QColor("gray"))

        pixmap = pixmap.scaled(150, 150, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)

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

        # ====== Buttons ======
        btn_dashboard = QtWidgets.QPushButton("Dashboard")
        btn_staff = QtWidgets.QPushButton("Users")
        btn_inventory = QtWidgets.QPushButton("Medicine Management")
        btn_report = QtWidgets.QPushButton("Reports")   # ✅ added
        btn_logout = QtWidgets.QPushButton("Log-out")

        buttons = [btn_dashboard, btn_staff, btn_inventory, btn_report, btn_logout]
        for btn in buttons:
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

        # -------- Dashboard Page --------
        dashboard_page = QtWidgets.QFrame()
        dashboard_layout = QtWidgets.QHBoxLayout(dashboard_page)
        dashboard_layout.setContentsMargins(20, 20, 20, 20)

        # Pie Chart
        pie_canvas = MplCanvas(width=4, height=4, dpi=100)
        categories = ["Antibiotics", "Painkiller", "Vitamins"]
        values = [50, 30, 20]
        colors = ["yellow", "pink", "brown"]
        pie_canvas.ax.pie(values, labels=categories, autopct="%1.1f%%", colors=colors)
        pie_canvas.ax.set_title("Medicine Categories", fontsize=14, fontweight="bold")

        # Bar Chart
        bar_canvas = MplCanvas(width=4, height=4, dpi=100)
        meds = ["Paracetamol", "Amoxicillin", "Vitamin C"]
        stock = [25, 85, 15]
        bar_canvas.ax.bar(meds, stock, color=["pink", "yellow", "brown"])
        bar_canvas.ax.set_title("Medicine Stock LVL", fontsize=14, fontweight="bold")

        dashboard_layout.addWidget(pie_canvas, 1)
        dashboard_layout.addWidget(bar_canvas, 1)

        # -------- Other Pages --------
        staff_page = AdminStaffControl()
        inventory_page = AdminInventory()
        report_page = AdminReport()  # ✅ added reports page

        # Add to stack
        self.stack.addWidget(dashboard_page)   # index 0
        self.stack.addWidget(staff_page)       # index 1
        self.stack.addWidget(inventory_page)   # index 2
        self.stack.addWidget(report_page)      # index 3 ✅

        # ================= Put Together =================
        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.stack, 1)

        # ================= Connect Buttons =================
        btn_dashboard.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        btn_staff.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        btn_inventory.clicked.connect(lambda: self.stack.setCurrentIndex(2))
        btn_report.clicked.connect(lambda: self.stack.setCurrentIndex(3))  # ✅ added
        btn_logout.clicked.connect(self.handle_logout)

    # ---------------- Handle Logout ----------------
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


# ---------------- Main Run ----------------
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    dashboard = AdminDashboard()
    dashboard.show()
    sys.exit(app.exec_())
