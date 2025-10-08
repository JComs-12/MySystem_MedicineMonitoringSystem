from PyQt5 import QtWidgets, QtCore, QtGui
import admin_staffcontrolDATA as staff_data


class AdminStaffControl(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        # in-memory storage for staff records (connected to admin_staffcontrolDATA)
        self.staff_data = staff_data.staff_records

        self.editing_index = None  # index of row being edited, None when not editing

        layout = QtWidgets.QVBoxLayout(self)

        # ===== Form Area =====
        form_layout = QtWidgets.QFormLayout()

        self.name_input = QtWidgets.QLineEdit()
        form_layout.addRow("Name:", self.name_input)

        # Password (masked, not shown in table)
        self.password_input = QtWidgets.QLineEdit()
        self.password_input.setEchoMode(QtWidgets.QLineEdit.Password)
        form_layout.addRow("Password:", self.password_input)

        # Gender (dropdown)
        self.gender_input = QtWidgets.QComboBox()
        self.gender_input.addItems(["Male", "Female", "Other"])
        form_layout.addRow("Gender:", self.gender_input)

        layout.addLayout(form_layout)

        # ===== Buttons =====
        btn_layout = QtWidgets.QHBoxLayout()
        self.add_btn = QtWidgets.QPushButton("Add Staff")
        self.edit_btn = QtWidgets.QPushButton("Edit Staff")
        self.delete_btn = QtWidgets.QPushButton("Delete Staff")
        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.edit_btn)
        btn_layout.addWidget(self.delete_btn)
        layout.addLayout(btn_layout)

        # ===== Table =====
        self.table = QtWidgets.QTableWidget()
        self.table.setColumnCount(2)  # Only Name and Gender
        self.table.setHorizontalHeaderLabels(["Name", "Gender"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QtWidgets.QTableView.SelectRows)
        self.table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        layout.addWidget(self.table)

        # ===== Connections =====
        self.add_btn.clicked.connect(self.add_staff)
        self.edit_btn.clicked.connect(self.edit_staff)
        self.delete_btn.clicked.connect(self.delete_staff)

    # -------------------------
    # Helper to append one row in table from staff_data[index]
    def _add_row_to_table(self, index):
        rec = self.staff_data[index]
        row = self.table.rowCount()
        self.table.insertRow(row)
        self.table.setItem(row, 0, QtWidgets.QTableWidgetItem(rec["name"]))
        self.table.setItem(row, 1, QtWidgets.QTableWidgetItem(rec["gender"]))

    # -------------------------
    def add_staff(self):
        name = self.name_input.text().strip()
        password = self.password_input.text().strip()
        gender = self.gender_input.currentText()

        if not name or not password:
            QtWidgets.QMessageBox.warning(self, "Input Error", "Name and Password are required!")
            return

        rec = {"name": name, "gender": gender, "password": password}
        self.staff_data.append(rec)
        self._add_row_to_table(len(self.staff_data) - 1)

        # Clear inputs after adding
        self.name_input.clear()
        self.password_input.clear()
        self.gender_input.setCurrentIndex(0)

        # Successfully added
        QtWidgets.QMessageBox.information(self, "Success", "Successfully Added!")

    # -------------------------
    def edit_staff(self):
        selected = self.table.currentRow()
        # If currently not in edit-mode: load data to inputs for editing
        if self.editing_index is None:
            if selected < 0:
                QtWidgets.QMessageBox.warning(self, "Selection Error", "Please select a staff to edit!")
                return

            # populate inputs with selected record (password not shown)
            rec = self.staff_data[selected]
            self.name_input.setText(rec["name"])
            self.password_input.clear()  # don't expose existing password
            idx = self.gender_input.findText(rec["gender"])
            if idx >= 0:
                self.gender_input.setCurrentIndex(idx)
            else:
                self.gender_input.setCurrentIndex(0)

            # Enter "save" mode
            self.editing_index = selected
            self.edit_btn.setText("Save Changes")
            self.add_btn.setEnabled(False)
            self.delete_btn.setEnabled(False)
            return

        # If editing_index is set => we are in save mode: validate and save changes
        if self.editing_index is not None:
            name = self.name_input.text().strip()
            password = self.password_input.text().strip()
            gender = self.gender_input.currentText()

            if not name:
                QtWidgets.QMessageBox.warning(self, "Input Error", "Name is required!")
                return

            # Update record: update password only if admin typed a new one
            rec = self.staff_data[self.editing_index]
            rec["name"] = name
            rec["gender"] = gender
            if password:
                rec["password"] = password  # overwrite only if provided

            # update table row
            self.table.setItem(self.editing_index, 0, QtWidgets.QTableWidgetItem(rec["name"]))
            self.table.setItem(self.editing_index, 1, QtWidgets.QTableWidgetItem(rec["gender"]))

            # Reset edit mode
            self.editing_index = None
            self.edit_btn.setText("Edit Staff")
            self.add_btn.setEnabled(True)
            self.delete_btn.setEnabled(True)

            # clear inputs
            self.name_input.clear()
            self.password_input.clear()
            self.gender_input.setCurrentIndex(0)

            QtWidgets.QMessageBox.information(self, "Success", "Successfully Edited!")

    # -------------------------
    def delete_staff(self):
        selected = self.table.currentRow()
        if selected < 0:
            QtWidgets.QMessageBox.warning(self, "Selection Error", "Please select a staff to delete!")
            return

        # Confirm deletion
        reply = QtWidgets.QMessageBox.question(
            self, "Confirm Delete", "Are you sure you want to delete the selected staff?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No, QtWidgets.QMessageBox.No
        )
        if reply != QtWidgets.QMessageBox.Yes:
            return

        # Remove from data and table
        self.staff_data.pop(selected)
        self.table.removeRow(selected)

        QtWidgets.QMessageBox.information(self, "Success", "Successfully Deleted!")

        # If we were editing a row below/at selected, cancel edit mode or adjust index
        if self.editing_index is not None:
            if selected == self.editing_index:
                # canceled editing because the row was deleted
                self.editing_index = None
                self.edit_btn.setText("Edit Staff")
                self.add_btn.setEnabled(True)
                self.delete_btn.setEnabled(True)
                self.name_input.clear()
                self.password_input.clear()
                self.gender_input.setCurrentIndex(0)
            elif selected < self.editing_index:
                # shift editing index left by one
                self.editing_index -= 1
