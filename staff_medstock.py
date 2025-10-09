# staff_medstock.py
from PyQt5 import QtWidgets, QtGui, QtCore
from datetime import datetime


# --- New Dialog for Adding/Updating Medicine ---
class MedicineFormDialog(QtWidgets.QDialog):
    """A dialog for entering or editing medicine details."""

    def __init__(self, medicine_data=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Medicine Details")
        # Default to empty dict for 'Add' mode
        self.data = medicine_data or {}

        # Layout and Form elements
        layout = QtWidgets.QFormLayout(self)

        self.name_input = QtWidgets.QLineEdit(self.data.get("name", ""))
        self.category_input = QtWidgets.QLineEdit(self.data.get("category", ""))

        self.stock_input = QtWidgets.QSpinBox()
        self.stock_input.setRange(0, 9999)
        self.stock_input.setValue(self.data.get("stock", 0))

        self.expiry_input = QtWidgets.QDateEdit()
        self.expiry_input.setCalendarPopup(True)
        self.expiry_input.setDisplayFormat("yyyy-MM-dd")

        # Set expiry date
        expiry_date_str = self.data.get("expiry", datetime.now().strftime("%Y-%m-%d"))
        try:
            date_obj = datetime.strptime(expiry_date_str, "%Y-%m-%d").date()
            self.expiry_input.setDate(QtCore.QDate(date_obj.year, date_obj.month, date_obj.day))
        except ValueError:
            # Fallback to current date if initial data has invalid format
            self.expiry_input.setDate(QtCore.QDate.currentDate())

        # If updating, disable name field to prevent accidental key change
        if self.data:
            self.name_input.setReadOnly(True)
            self.name_input.setStyleSheet("background-color: #f0f0f0;")

        layout.addRow("Name:", self.name_input)
        layout.addRow("Category:", self.category_input)
        layout.addRow("Stock:", self.stock_input)
        layout.addRow("Expiry Date:", self.expiry_input)

        # Dialog buttons (Save and Cancel)
        button_box = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.Save | QtWidgets.QDialogButtonBox.Cancel,
            QtCore.Qt.Horizontal, self)

        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)

        layout.addWidget(button_box)

    def get_data(self):
        """Returns the collected data dictionary after a simple validation."""
        name = self.name_input.text().strip()
        if not name:
            QtWidgets.QMessageBox.warning(self, "Input Error", "Medicine Name cannot be empty.")
            return None

        return {
            "name": name,
            "category": self.category_input.text().strip(),
            "stock": self.stock_input.value(),
            "expiry": self.expiry_input.date().toString("yyyy-MM-dd")
        }


# --- Main Panel Class ---
class StaffMedStockPanel(QtWidgets.QWidget):
    def __init__(self, medicines_list=None):
        super().__init__()
        self.setObjectName("StaffMedStockPanel")
        # Use the provided list or load sample data
        self.medicines = medicines_list or self._load_sample_data()
        self._build_ui()
        self._load_table()

    def _build_ui(self):
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        title = QtWidgets.QLabel("Medicine Stock Management")
        title.setFont(QtGui.QFont("Serif", 18, QtGui.QFont.Bold))
        layout.addWidget(title)

        # Medicine table
        self.table = QtWidgets.QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Name", "Category", "Stock", "Expiry Date", "Status"])

        # FIX: Ensure the table takes up the entire width of the panel
        self.table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        # self.table.horizontalHeader().setStretchLastSection(True) # Removed as Stretch mode handles this

        # Allow selecting rows, but prevent direct cell editing
        self.table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table, 2)

        # --- CRUD Buttons Layout ---
        button_layout = QtWidgets.QHBoxLayout()

        self.add_button = QtWidgets.QPushButton("Add New Medicine")
        self.update_button = QtWidgets.QPushButton("Update Selected")
        self.delete_button = QtWidgets.QPushButton("Delete Selected")

        # Add some custom styling for better UX
        self.add_button.setStyleSheet("background-color: #4CAF50; color: white; padding: 10px; border-radius: 5px;")
        self.update_button.setStyleSheet("background-color: #2196F3; color: white; padding: 10px; border-radius: 5px;")
        self.delete_button.setStyleSheet("background-color: #f44336; color: white; padding: 10px; border-radius: 5px;")

        button_layout.addWidget(self.add_button)
        button_layout.addWidget(self.update_button)
        button_layout.addWidget(self.delete_button)

        layout.addLayout(button_layout)

        # Connect button signals to handler methods
        self.add_button.clicked.connect(self._add_button_clicked)
        self.update_button.clicked.connect(self._update_button_clicked)
        self.delete_button.clicked.connect(self._delete_button_clicked)
        # --- End: CRUD Buttons Layout ---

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
        """Reloads the table and recalculates alerts based on current data."""
        self.table.setRowCount(0)
        self.alerts_list.clear()
        today = datetime.now().date()

        for med in self.medicines:
            row = self.table.rowCount()
            self.table.insertRow(row)

            # Fill table data
            self.table.setItem(row, 0, QtWidgets.QTableWidgetItem(med["name"]))
            self.table.setItem(row, 1, QtWidgets.QTableWidgetItem(med["category"]))
            self.table.setItem(row, 2, QtWidgets.QTableWidgetItem(str(med["stock"])))
            self.table.setItem(row, 3, QtWidgets.QTableWidgetItem(med["expiry"]))

            # Status check (including a check for invalid date format)
            status = "Available"
            expiry_date = today  # default for safe comparison

            try:
                expiry_date = datetime.strptime(med["expiry"], "%Y-%m-%d").date()
            except ValueError:
                status = "Invalid Date"
                self._add_alert(f"{med['name']} has an INVALID expiry date!")

            if status != "Invalid Date":
                if med["stock"] <= 0:
                    status = "Out of Stock"
                    self._add_alert(f"{med['name']} is OUT OF STOCK!")
                elif med["stock"] < 10:
                    status = "Low Stock"
                    self._add_alert(f"{med['name']} stock is LOW ({med['stock']} left)")
                elif expiry_date < today:
                    status = "Expired"
                    self._add_alert(f"{med['name']} has EXPIRED on {med['expiry']}")

            item_status = QtWidgets.QTableWidgetItem(status)

            # Style row depending on status
            if status in ["Expired", "Invalid Date"]:
                item_status.setBackground(QtGui.QColor("red"))
                item_status.setForeground(QtGui.QColor("white"))
            elif status == "Low Stock":
                item_status.setBackground(QtGui.QColor("#ffc107"))  # Amber/Yellow
            elif status == "Out of Stock":
                item_status.setBackground(QtGui.QColor("darkred"))
                item_status.setForeground(QtGui.QColor("white"))
            else:
                item_status.setBackground(QtGui.QColor("#4CAF50"))  # Green/Available
                item_status.setForeground(QtGui.QColor("white"))

            self.table.setItem(row, 4, item_status)

        # Removed self.table.resizeColumnsToContents() as QHeaderView.Stretch handles width
        # This call would override QHeaderView.Stretch, causing the shrinking issue.

    def _add_alert(self, msg):
        self.alerts_list.addItem(msg)

    # --- CRUD Handler Methods (Connected to Buttons) ---

    def _get_selected_medicine_name(self):
        """Helper to get the name of the medicine selected in the table."""
        selected_rows = self.table.selectedIndexes()
        if not selected_rows:
            return None
        # Name is always in the first column (index 0)
        row = selected_rows[0].row()
        return self.table.item(row, 0).text()

    def _add_button_clicked(self):
        """Opens the dialog to add a new medicine."""
        dialog = MedicineFormDialog(parent=self)
        if dialog.exec_() == QtWidgets.QDialog.Accepted:
            new_data = dialog.get_data()
            if new_data:
                self._add_medicine(new_data)

    def _update_button_clicked(self):
        """Opens the dialog to update the selected medicine."""
        med_name = self._get_selected_medicine_name()

        if not med_name:
            QtWidgets.QMessageBox.warning(self, "Selection Error", "Please select a medicine row to update.")
            return

        # Find the medicine data in the list using its name (the key)
        current_data = next((med for med in self.medicines if med["name"] == med_name), None)

        if current_data:
            # Pass the current data to the dialog for pre-filling
            dialog = MedicineFormDialog(medicine_data=current_data, parent=self)
            if dialog.exec_() == QtWidgets.QDialog.Accepted:
                new_data = dialog.get_data()
                if new_data:
                    # The dialog preserves the original name since the field is read-only
                    self._update_medicine(med_name, new_data)
        else:
            QtWidgets.QMessageBox.critical(self, "Data Error", f"Could not find data for '{med_name}'.")

    def _delete_button_clicked(self):
        """Prompts for confirmation and deletes the selected medicine."""
        med_name = self._get_selected_medicine_name()

        if not med_name:
            QtWidgets.QMessageBox.warning(self, "Selection Error", "Please select a medicine row to delete.")
            return

        # Confirmation box
        reply = QtWidgets.QMessageBox.question(
            self, 'Confirm Deletion',
            f"Are you sure you want to delete the medicine: \n\n'{med_name}'?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.No)

        if reply == QtWidgets.QMessageBox.Yes:
            self._delete_medicine(med_name)

    # --- Core CRUD Logic (Manipulates the self.medicines list) ---

    def _add_medicine(self, data):
        """Adds a new medicine record to the list."""
        # Check for duplicates based on name
        if any(med["name"] == data["name"] for med in self.medicines):
            QtWidgets.QMessageBox.warning(self, "Duplicate Error", f"Medicine '{data['name']}' already exists.")
            return

        self.medicines.append(data)
        self._load_table()  # Refresh the table view
        QtWidgets.QMessageBox.information(self, "Success", f"Medicine '{data['name']}' added successfully.")

    def _update_medicine(self, original_name, new_data):
        """Updates an existing medicine record."""
        for i, med in enumerate(self.medicines):
            if med["name"] == original_name:
                # Update the record in place
                # Note: new_data already contains the correct, original name
                self.medicines[i] = new_data
                self._load_table()  # Refresh the table view
                QtWidgets.QMessageBox.information(self, "Success", f"Medicine '{original_name}' updated successfully.")
                return

    def _delete_medicine(self, name):
        """Deletes a medicine record by name."""
        # Use a list comprehension to filter out the medicine to be deleted
        initial_length = len(self.medicines)
        self.medicines = [med for med in self.medicines if med["name"] != name]

        if len(self.medicines) < initial_length:
            self._load_table()  # Refresh the table view
            QtWidgets.QMessageBox.information(self, "Success", f"Medicine '{name}' deleted successfully.")
        else:
            QtWidgets.QMessageBox.critical(self, "Error", f"Could not find medicine '{name}' for deletion.")


# --- Example Usage (Main block for testing the panel) ---
if __name__ == '__main__':
    import sys

    # This block is for demonstrating the UI. To run, you need a PyQt5 environment.
    app = QtWidgets.QApplication(sys.argv)

    # Example to show initial data
    initial_data = [
        {"name": "Aspirin", "category": "Pain Relief", "stock": 15, "expiry": "2024-10-31"},
        {"name": "Loratadine", "category": "Allergy", "stock": 8, "expiry": "2025-05-20"},
        {"name": "Metformin", "category": "Diabetes", "stock": 60, "expiry": "2026-08-01"},
    ]

    main_window = QtWidgets.QMainWindow()
    main_window.setWindowTitle("Staff Medicine Stock Panel (Demo)")

    panel = StaffMedStockPanel(medicines_list=initial_data)
    main_window.setCentralWidget(panel)
    main_window.resize(800, 600)
    main_window.show()

    sys.exit(app.exec_())
