# staff_history.py
from PyQt5 import QtWidgets, QtGui, QtCore
import datetime


class StaffHistoryPanel(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        layout = QtWidgets.QVBoxLayout(self)

        # ===== Title =====
        title = QtWidgets.QLabel("Staff History: Medicine Stock Logs")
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
                border: 1px solid white;
            }
        """)
        layout.addWidget(self.table)

        # ===== Buttons =====
        btn_layout = QtWidgets.QHBoxLayout()
        self.btn_refresh = QtWidgets.QPushButton("Refresh Log")
        self.btn_clear = QtWidgets.QPushButton("Clear History (Demo)")

        # Consistent styling for buttons
        buttons = [self.btn_refresh, self.btn_clear]
        for btn in buttons:
            btn.setStyleSheet("""
                QPushButton {
                    background-color: lightgray;
                    border: 1px solid darkgray;
                    border-radius: 8px;
                    padding: 8px;
                }
                QPushButton:hover {
                    background-color: silver;
                }
            """)
            btn_layout.addWidget(btn)

        layout.addLayout(btn_layout)

        # ===== Dummy Data for Medicines Only (FIXED) =====
        today_str = datetime.date.today().strftime("%Y-%m-%d")
        yesterday = datetime.date.today() - datetime.timedelta(days=1)
        yesterday_str = yesterday.strftime("%Y-%m-%d")

        self.history_records = [
            (today_str, "Stock Added", "Paracetamol stock increased by 50 units."),
            (today_str, "Expiry Noted", "Amoxicillin expiration date updated to 2026-03-01."),
            (yesterday_str, "Item Deleted", "Ibuprofen record removed due to full expiration."),
            (yesterday_str, "Stock Used", "Vitamin C stock decreased by 5 units."),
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
        # In a real application, you would delete data from a database here.
        self.history_records = []
        self.load_history()
        QtWidgets.QMessageBox.information(self, "History Cleared", "The demonstration history log has been cleared.")


# --- Example Usage (Main block for testing the panel) ---
if __name__ == '__main__':
    import sys

    # This block is for demonstrating the UI. To run, you need a PyQt5 environment.
    app = QtWidgets.QApplication(sys.argv)

    main_window = QtWidgets.QMainWindow()
    main_window.setWindowTitle("Staff History Panel (Demo)")

    panel = StaffHistoryPanel()
    main_window.setCentralWidget(panel)
    main_window.resize(650, 450)
    main_window.show()

    sys.exit(app.exec_())
