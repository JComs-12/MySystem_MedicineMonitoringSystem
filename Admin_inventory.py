from PyQt5 import QtWidgets, QtCore, QtGui
import sys
from datetime import datetime, date, timedelta  # Import datetime and timedelta for date calculations

# ==============================================================================
# 1. EMBEDDED SAMPLE DATA (Replaces missing admin_inventoryDATA for runnable code)
# ==============================================================================
# This dictionary simulates data storage where keys are categories and values
# are lists of medicine dictionaries.
INVENTORY_DATA = {
    "Pain Relief": [
        {"name": "Paracetamol (500mg)", "stock": 150, "expiry": "2026-10-01"},
        # Near expiry (Yellow)
        {"name": "Aspirin (325mg)", "stock": 50, "expiry": (date.today() + timedelta(days=60)).strftime("%Y-%m-%d")},
        # Out of Stock (Red)
        {"name": "Ibuprofen (200mg)", "stock": 0, "expiry": "2025-05-15"},
    ],
    "Antibiotics": [
        # Expired (Red)
        {"name": "Amoxicillin (250mg)", "stock": 12, "expiry": "2024-01-30"},
        # Low Stock (Orange)
        {"name": "Azithromycin (500mg)", "stock": 5, "expiry": "2027-01-20"},
    ],
    "Vitamins": [
        {"name": "Vitamin C (1000mg)", "stock": 220, "expiry": "2026-03-01"},
    ]
}


# Functions to simulate database interaction for loading data
def get_all_categories():
    """Returns a list of all category names."""
    return sorted(list(INVENTORY_DATA.keys()))


def get_medicines(category):
    """Returns the list of medicines for a given category."""
    return INVENTORY_DATA.get(category, [])


# ==============================================================================
# 2. ADMIN INVENTORY CLASS (Read-Only)
# ==============================================================================
class AdminInventory(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Admin Inventory: Medicine Stock Viewer")
        self.resize(850, 600)

        # track selected category
        self.current_category = None

        # ------------------ Layouts ------------------
        main_layout = QtWidgets.QHBoxLayout(self)

        # ----- Left panel (categories) -----
        left_frame = QtWidgets.QFrame()
        left_frame.setFrameShape(QtWidgets.QFrame.StyledPanel)
        left_layout = QtWidgets.QVBoxLayout(left_frame)

        left_title = QtWidgets.QLabel("Medicine Categories")
        left_title.setFont(QtGui.QFont("Serif", 16, QtGui.QFont.Bold))
        left_title.setStyleSheet("color: #007bff;")
        left_layout.addWidget(left_title)

        self.category_list = QtWidgets.QListWidget()
        self.category_list.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
        self.category_list.itemClicked.connect(self.on_category_selected)
        self.category_list.setStyleSheet("""
            QListWidget {
                border: 1px solid #ccc;
                font-size: 14px;
            }
            QListWidget::item:selected {
                background-color: #e6f0ff;
                color: #007bff;
            }
        """)
        left_layout.addWidget(self.category_list, 1)

        main_layout.addWidget(left_frame)

        # ----- Right panel (medicines) -----
        right_frame = QtWidgets.QFrame()
        right_frame.setFrameShape(QtWidgets.QFrame.StyledPanel)
        right_layout = QtWidgets.QVBoxLayout(right_frame)

        self.right_title = QtWidgets.QLabel("Select a category to view stock")
        self.right_title.setFont(QtGui.QFont("Serif", 18, QtGui.QFont.Bold))
        self.right_title.setAlignment(QtCore.Qt.AlignCenter)
        self.right_title.setStyleSheet("color: #333;")  # Fixed the error here
        right_layout.addWidget(self.right_title)

        self.meds_table = QtWidgets.QTableWidget()
        # Increased column count to 4 for the new Status column
        self.meds_table.setColumnCount(4)
        self.meds_table.setHorizontalHeaderLabels(["Name", "Stock", "Expiry Date", "Status"])
        self.meds_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self.meds_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.meds_table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.meds_table.setStyleSheet("""
            QTableWidget {
                border: 1px solid #ccc;
                alternate-background-color: #f7f7f7;
            }
            QHeaderView::section {
                background-color: #007bff;
                color: white;
                padding: 8px;
                font-weight: bold;
            }
        """)
        right_layout.addWidget(self.meds_table, 1)

        main_layout.addWidget(right_frame, 1)

        # Load initial data
        self.load_categories()

    # --- Read-Only Methods ---

    def load_categories(self):
        """Loads categories into the list widget."""
        self.category_list.clear()
        categories = get_all_categories()
        for cat in categories:
            self.category_list.addItem(cat)

    def on_category_selected(self, item):
        """Updates the medicine table when a category is selected."""
        self.current_category = item.text()
        self.right_title.setText(f"Stock for: {self.current_category}")
        self.load_medicines(self.current_category)

    def load_medicines(self, category):
        """Populates the medicine table for the selected category with color indicators."""
        self.meds_table.setRowCount(0)
        meds = get_medicines(category)
        today = date.today()

        for med in meds:
            row = self.meds_table.rowCount()
            self.meds_table.insertRow(row)

            # 1. Populate basic columns
            self.meds_table.setItem(row, 0, QtWidgets.QTableWidgetItem(med["name"]))
            self.meds_table.setItem(row, 1, QtWidgets.QTableWidgetItem(str(med["stock"])))
            self.meds_table.setItem(row, 2, QtWidgets.QTableWidgetItem(med["expiry"]))

            # 2. Determine Status and Colors
            status = "Available"
            color = QtGui.QColor("#4CAF50")  # Green for Available
            text_color = QtGui.QColor("white")

            is_critical_row_color = False

            try:
                expiry_date = datetime.strptime(med["expiry"], "%Y-%m-%d").date()

                # Check for major issues first (Out of Stock / Expired)
                if int(med["stock"]) <= 0:
                    status = "Out of Stock"
                    color = QtGui.QColor("#F44336")  # Red
                    text_color = QtGui.QColor("white")
                    is_critical_row_color = True
                elif expiry_date < today:
                    status = "Expired"
                    color = QtGui.QColor("#9C27B0")  # Purple/Expired
                    text_color = QtGui.QColor("white")
                    is_critical_row_color = True

                # Check for warnings (Low Stock / Near Expiry)
                elif int(med["stock"]) < 10:
                    status = "Low Stock"
                    color = QtGui.QColor("#FF9800")  # Orange
                    text_color = QtGui.QColor("black")
                elif expiry_date < today + timedelta(days=90):
                    status = "Near Expiry (<90 days)"
                    color = QtGui.QColor("#FFEB3B")  # Yellow
                    text_color = QtGui.QColor("black")

                # If status is "Available" (Green), use white text (already set above)

            except ValueError:
                status = "Invalid Expiry Date"
                color = QtGui.QColor("#607D8B")  # Blue-Gray
                text_color = QtGui.QColor("white")
                is_critical_row_color = True

            # 3. Create, Format, and Set Status Item (Column 3)
            # This is the item that holds the status text and its specific color.
            status_item = QtWidgets.QTableWidgetItem(status)
            status_item.setBackground(color)
            status_item.setForeground(text_color)
            self.meds_table.setItem(row, 3, status_item)  # The item is set here.

            # 4. Apply background color to the entire row ONLY for critical issues
            # (Red/Out of Stock, Purple/Expired, Blue-Gray/Invalid Date)
            if is_critical_row_color:
                # Iterate over columns 0, 1, and 2 (Name, Stock, Expiry Date)
                for col in range(self.meds_table.columnCount() - 1):
                    item = self.meds_table.item(row, col)
                    # We only modify the existing item's background/foreground
                    if item:
                        item.setBackground(color)
                        item.setForeground(text_color)

            # Non-critical statuses (Available, Low Stock, Near Expiry) will only
            # have their colors applied to the Status column (Column 3) by Step 3.
            # This ensures "Available" remains Green only in that column.


# --- Example Usage (Main block for testing the panel) ---
if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)

    main_window = QtWidgets.QMainWindow()
    main_window.setWindowTitle("Admin Inventory (Read Only Demo)")

    panel = AdminInventory()
    main_window.setCentralWidget(panel)
    main_window.resize(900, 600)
    main_window.show()

    sys.exit(app.exec_())
