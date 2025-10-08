# staff_medstock.py
from PyQt5 import QtWidgets, QtGui, QtCore
from datetime import datetime

class StaffMedStockPanel(QtWidgets.QWidget):
    def __init__(self, medicines_list=None):
        super().__init__()
        self.setObjectName("StaffMedStockPanel")
        self.medicines = medicines_list or self._load_sample_data()
        self._build_ui()
        self._load_table()

    def _build_ui(self):
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        title = QtWidgets.QLabel("Medicine Stock (View Only)")
        title.setFont(QtGui.QFont("Serif", 18, QtGui.QFont.Bold))
        layout.addWidget(title)

        # Medicine table
        self.table = QtWidgets.QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Name", "Category", "Stock", "Expiry Date", "Status"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)  # read-only
        self.table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table, 2)

        # Alerts section
        alerts_title = QtWidgets.QLabel("Notifications / Alerts")
        alerts_title.setFont(QtGui.QFont("Serif", 14, QtGui.QFont.Bold))
        layout.addWidget(alerts_title)

        self.alerts_list = QtWidgets.QListWidget()
        self.alerts_list.setStyleSheet("color: red; font-weight: bold;")
        layout.addWidget(self.alerts_list, 1)

    def _load_sample_data(self):
        """Temporary sample data for testing."""
        return [
            {"name": "Paracetamol", "category": "Pain Relief", "stock": 25, "expiry": "2025-12-01"},
            {"name": "Amoxicillin", "category": "Antibiotic", "stock": 5, "expiry": "2025-11-01"},
            {"name": "Ibuprofen", "category": "Pain Relief", "stock": 0, "expiry": "2025-08-15"},
            {"name": "Vitamin C", "category": "Supplement", "stock": 40, "expiry": "2026-02-20"},
        ]

    def _load_table(self):
        self.table.setRowCount(0)
        self.alerts_list.clear()
        today = datetime.now().date()

        for med in self.medicines:
            row = self.table.rowCount()
            self.table.insertRow(row)

            # Fill table
            self.table.setItem(row, 0, QtWidgets.QTableWidgetItem(med["name"]))
            self.table.setItem(row, 1, QtWidgets.QTableWidgetItem(med["category"]))
            self.table.setItem(row, 2, QtWidgets.QTableWidgetItem(str(med["stock"])))
            self.table.setItem(row, 3, QtWidgets.QTableWidgetItem(med["expiry"]))

            # Status check
            expiry_date = datetime.strptime(med["expiry"], "%Y-%m-%d").date()
            if med["stock"] <= 0:
                status = "Out of Stock"
                self._add_alert(f"{med['name']} is OUT OF STOCK!")
            elif med["stock"] < 10:
                status = "Low Stock"
                self._add_alert(f"{med['name']} stock is LOW ({med['stock']} left)")
            elif expiry_date < today:
                status = "Expired"
                self._add_alert(f"{med['name']} has EXPIRED on {expiry_date}")
            else:
                status = "Available"

            item_status = QtWidgets.QTableWidgetItem(status)

            # Style row depending on status
            if status == "Expired":
                item_status.setBackground(QtGui.QColor("red"))
                item_status.setForeground(QtGui.QColor("white"))
            elif status == "Low Stock":
                item_status.setBackground(QtGui.QColor("yellow"))
            elif status == "Out of Stock":
                item_status.setBackground(QtGui.QColor("darkred"))
                item_status.setForeground(QtGui.QColor("white"))

            self.table.setItem(row, 4, item_status)

        self.table.resizeColumnsToContents()

    def _add_alert(self, msg):
        self.alerts_list.addItem(msg)