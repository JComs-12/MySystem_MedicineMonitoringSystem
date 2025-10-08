# staff_history.py
from PyQt5 import QtWidgets, QtGui, QtCore
import datetime


class StaffHistoryPanel(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        layout = QtWidgets.QVBoxLayout(self)

        # ===== Title =====
        title = QtWidgets.QLabel("Staff History")
        title.setFont(QtGui.QFont("Serif", 20, QtGui.QFont.Bold))
        title.setAlignment(QtCore.Qt.AlignCenter)
        title.setStyleSheet("color: firebrick; margin: 15px;")
        layout.addWidget(title)

        # ===== History Table =====
        self.table = QtWidgets.QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Date", "Action", "Details"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #fffaf0;
                alternate-background-color: #ffe4e1;
                border: 1px solid firebrick;
            }
            QHeaderView::section {
                background-color: firebrick;
                color: white;
                padding: 5px;
                border: none;
            }
        """)
        layout.addWidget(self.table, 1)

        # ===== Buttons =====
        btn_layout = QtWidgets.QHBoxLayout()
        self.btn_refresh = QtWidgets.QPushButton("Refresh")
        self.btn_clear = QtWidgets.QPushButton("Clear History")

        for btn in [self.btn_refresh, self.btn_clear]:
            btn.setFont(QtGui.QFont("Serif", 14, QtGui.QFont.Bold))
            btn.setStyleSheet("""
                QPushButton {
                    background-color: lightgray;
                    border-radius: 8px;
                    padding: 8px;
                }
                QPushButton:hover {
                    background-color: silver;
                }
            """)
            btn_layout.addWidget(btn)

        layout.addLayout(btn_layout)

        # ===== Dummy Data for Now =====
        self.history_records = [
            (datetime.date.today().strftime("%Y-%m-%d"), "Patient Added", "John Doe registered"),
            (datetime.date.today().strftime("%Y-%m-%d"), "Medicine Given", "Paracetamol given to Jane Smith"),
            (datetime.date.today().strftime("%Y-%m-%d"), "Patient Updated", "Mary Ann’s address updated"),
        ]

        # Load initial history
        self.load_history()

        # Connect buttons
        self.btn_refresh.clicked.connect(self.load_history)
        self.btn_clear.clicked.connect(self.clear_history)

    def load_history(self):
        """Load history records into the table."""
        self.table.setRowCount(0)
        for row_data in self.history_records:
            row = self.table.rowCount()
            self.table.insertRow(row)
            for col, val in enumerate(row_data):
                self.table.setItem(row, col, QtWidgets.QTableWidgetItem(val))

    def clear_history(self):
        """Clear the table (simulate deleting history)."""
        self.table.setRowCount(0)
        QtWidgets.QMessageBox.information(self, "Cleared", "History table cleared (temporary).")