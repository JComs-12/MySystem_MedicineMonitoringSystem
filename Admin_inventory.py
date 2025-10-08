from PyQt5 import QtWidgets, QtCore, QtGui
import admin_inventoryDATA as inv_data



class AdminInventory(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Admin Inventory")
        self.resize(900, 600)

        # track selected category
        self.current_category = None

        # ------------------ Layouts ------------------
        main_layout = QtWidgets.QHBoxLayout(self)

        # ----- Left panel (categories) -----
        left_frame = QtWidgets.QFrame()
        left_layout = QtWidgets.QVBoxLayout(left_frame)

        left_title = QtWidgets.QLabel("Categories")
        left_title.setFont(QtGui.QFont("Serif", 14, QtGui.QFont.Bold))
        left_layout.addWidget(left_title)

        self.category_list = QtWidgets.QListWidget()
        self.category_list.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
        self.category_list.itemClicked.connect(self.on_category_selected)
        left_layout.addWidget(self.category_list, 1)

        # Category buttons
        cat_btn_layout = QtWidgets.QHBoxLayout()
        self.cat_add_btn = QtWidgets.QPushButton("Add Category")
        self.cat_edit_btn = QtWidgets.QPushButton("Edit Category")
        self.cat_del_btn = QtWidgets.QPushButton("Delete Category")
        cat_btn_layout.addWidget(self.cat_add_btn)
        cat_btn_layout.addWidget(self.cat_edit_btn)
        left_layout.addLayout(cat_btn_layout)
        left_layout.addWidget(self.cat_del_btn)

        self.cat_add_btn.clicked.connect(self.add_category)
        self.cat_edit_btn.clicked.connect(self.edit_category)
        self.cat_del_btn.clicked.connect(self.delete_category)

        main_layout.addWidget(left_frame)

        # ----- Right panel (medicines) -----
        right_frame = QtWidgets.QFrame()
        right_layout = QtWidgets.QVBoxLayout(right_frame)

        self.right_title = QtWidgets.QLabel("Select a category")
        self.right_title.setFont(QtGui.QFont("Serif", 16, QtGui.QFont.Bold))
        self.right_title.setAlignment(QtCore.Qt.AlignCenter)
        right_layout.addWidget(self.right_title)

        self.meds_table = QtWidgets.QTableWidget()
        self.meds_table.setColumnCount(5)
        self.meds_table.setHorizontalHeaderLabels(["Medicine", "Stock", "Expiry", "", ""])
        self.meds_table.horizontalHeader().setSectionResizeMode(0, QtWidgets.QHeaderView.Stretch)
        self.meds_table.horizontalHeader().setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeToContents)
        self.meds_table.horizontalHeader().setSectionResizeMode(2, QtWidgets.QHeaderView.ResizeToContents)
        self.meds_table.horizontalHeader().setSectionResizeMode(3, QtWidgets.QHeaderView.ResizeToContents)
        self.meds_table.horizontalHeader().setSectionResizeMode(4, QtWidgets.QHeaderView.ResizeToContents)
        self.meds_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        right_layout.addWidget(self.meds_table, 1)

        meds_btn_layout = QtWidgets.QHBoxLayout()
        meds_btn_layout.addStretch(1)
        self.meds_add_btn = QtWidgets.QPushButton("Add")
        self.meds_delete_btn = QtWidgets.QPushButton("Delete")
        self.meds_add_btn.setFixedSize(140, 50)
        self.meds_delete_btn.setFixedSize(140, 50)
        meds_btn_layout.addWidget(self.meds_add_btn)
        meds_btn_layout.addSpacing(20)
        meds_btn_layout.addWidget(self.meds_delete_btn)
        meds_btn_layout.addStretch(1)
        right_layout.addLayout(meds_btn_layout)

        self.meds_add_btn.clicked.connect(self.add_medicine)
        self.meds_delete_btn.clicked.connect(self.delete_medicine)

        main_layout.addWidget(right_frame, 1)

        # Load categories
        self.refresh_category_list()

    # ------------------ Category helpers ------------------
    def refresh_category_list(self):
        self.category_list.clear()
        for cat in sorted(inv_data.get_all_categories()):
            self.category_list.addItem(QtWidgets.QListWidgetItem(cat))

    def on_category_selected(self, item):
        self.current_category = item.text()
        self.right_title.setText(self.current_category)
        self.load_medicines(self.current_category)

    def add_category(self):
        text, ok = QtWidgets.QInputDialog.getText(self, "Add Category", "Category name:")
        if not ok or not text.strip():
            return
        name = text.strip()
        if name in inv_data.get_all_categories():
            QtWidgets.QMessageBox.warning(self, "Already exists", "Category already exists.")
            return
        inv_data.add_category(name)
        self.refresh_category_list()
        QtWidgets.QMessageBox.information(self, "Success", f"Category '{name}' added successfully!")

    def edit_category(self):
        item = self.category_list.currentItem()
        if not item:
            QtWidgets.QMessageBox.warning(self, "No Selection", "Please select a category to edit.")
            return
        old = item.text()
        text, ok = QtWidgets.QInputDialog.getText(self, "Edit Category", "Rename category:", text=old)
        if not ok or not text.strip():
            return
        new = text.strip()
        if new in inv_data.get_all_categories():
            QtWidgets.QMessageBox.warning(self, "Already exists", "Category already exists.")
            return
        inv_data.rename_category(old, new)
        self.refresh_category_list()
        QtWidgets.QMessageBox.information(self, "Success", f"Category renamed to '{new}'")

    def delete_category(self):
        item = self.category_list.currentItem()
        if not item:
            QtWidgets.QMessageBox.warning(self, "No Selection", "Please select a category to delete.")
            return
        name = item.text()
        reply = QtWidgets.QMessageBox.question(
            self, "Confirm Delete",
            f"Delete category '{name}' and all its medicines?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No
        )
        if reply != QtWidgets.QMessageBox.Yes:
            return
        inv_data.delete_category(name)
        if self.current_category == name:
            self.current_category = None
            self.right_title.setText("Select a category")
            self.meds_table.setRowCount(0)
        self.refresh_category_list()
        QtWidgets.QMessageBox.information(self, "Success", f"Category '{name}' deleted")

    # ------------------ Medicines helpers ------------------
    def load_medicines(self, category):
        medicines = inv_data.get_medicines(category)
        self.meds_table.setRowCount(0)
        for rec in medicines:
            self._append_med_row(rec["name"], rec["stock"], rec.get("expiry", "N/A"))

    def _append_med_row(self, name, stock, expiry):
        r = self.meds_table.rowCount()
        self.meds_table.insertRow(r)

        # Medicine name
        self.meds_table.setItem(r, 0, QtWidgets.QTableWidgetItem(name))

        # Stock column
        stock_item = QtWidgets.QTableWidgetItem(str(stock))
        stock_item.setTextAlignment(QtCore.Qt.AlignCenter)
        self.meds_table.setItem(r, 1, stock_item)

        # Expiry column
        expiry_item = QtWidgets.QTableWidgetItem(expiry)
        expiry_item.setTextAlignment(QtCore.Qt.AlignCenter)
        self.meds_table.setItem(r, 2, expiry_item)

        # Color alerts
        if stock < 10:
            stock_item.setBackground(QtGui.QColor("red"))
            stock_item.setForeground(QtGui.QColor("white"))
        elif stock < 30:
            stock_item.setBackground(QtGui.QColor("yellow"))

        # Expiry alert (simple: expired if year < current year)
        from datetime import datetime
        try:
            exp_date = datetime.strptime(expiry, "%Y-%m-%d")
            if exp_date < datetime.now():
                expiry_item.setBackground(QtGui.QColor("red"))
                expiry_item.setForeground(QtGui.QColor("white"))
        except:
            pass  # if expiry is N/A or wrong format

        # Buttons
        edit_btn = QtWidgets.QPushButton("Edit")
        edit_btn.clicked.connect(lambda _, row=r: self.edit_medicine_row(row))
        self.meds_table.setCellWidget(r, 3, edit_btn)

        del_btn = QtWidgets.QPushButton("Delete")
        del_btn.clicked.connect(lambda _, row=r: self.delete_medicine_row(row))
        self.meds_table.setCellWidget(r, 4, del_btn)

    def add_medicine(self):
        if not self.current_category:
            QtWidgets.QMessageBox.warning(self, "No Category", "Select a category first.")
            return
        dlg = MedicineDialog(parent=self, title="Add Medicine")
        if dlg.exec_() != QtWidgets.QDialog.Accepted:
            return
        name, stock, expiry = dlg.get_data()
        inv_data.add_medicine(self.current_category, {"name": name, "stock": stock, "expiry": expiry})
        self.load_medicines(self.current_category)
        QtWidgets.QMessageBox.information(self, "Success", f"Medicine '{name}' added to '{self.current_category}'")

    def edit_medicine_row(self, row_index):
        meds = inv_data.get_medicines(self.current_category)
        if row_index < 0 or row_index >= len(meds):
            return
        rec = meds[row_index]
        dlg = MedicineDialog(self, "Edit Medicine", rec["name"], rec["stock"], rec.get("expiry", "N/A"))
        if dlg.exec_() != QtWidgets.QDialog.Accepted:
            return
        name, stock, expiry = dlg.get_data()
        inv_data.update_medicine(self.current_category, row_index, {"name": name, "stock": stock, "expiry": expiry})
        self.load_medicines(self.current_category)
        QtWidgets.QMessageBox.information(self, "Success", "Medicine updated successfully!")

    def delete_medicine_row(self, row_index):
        meds = inv_data.get_medicines(self.current_category)
        if row_index < 0 or row_index >= len(meds):
            return
        rec = meds[row_index]
        reply = QtWidgets.QMessageBox.question(
            self, "Confirm Delete",
            f"Delete medicine '{rec['name']}'?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No
        )
        if reply != QtWidgets.QMessageBox.Yes:
            return
        inv_data.delete_medicine(self.current_category, row_index)
        self.load_medicines(self.current_category)
        QtWidgets.QMessageBox.information(self, "Success", "Medicine deleted successfully!")

    def delete_medicine(self):
        row = self.meds_table.currentRow()
        if row < 0:
            QtWidgets.QMessageBox.warning(self, "No Selection", "Please select a medicine to delete.")
            return
        self.delete_medicine_row(row)


class MedicineDialog(QtWidgets.QDialog):
    def __init__(self, parent=None, title="Medicine", name="", stock=0, expiry=""):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setFixedSize(360, 200)
        layout = QtWidgets.QVBoxLayout(self)
        form = QtWidgets.QFormLayout()
        self.name_edit = QtWidgets.QLineEdit(name)
        self.stock_spin = QtWidgets.QSpinBox()
        self.stock_spin.setRange(0, 1000000)
        self.stock_spin.setValue(stock)
        self.expiry_edit = QtWidgets.QLineEdit(expiry)
        self.expiry_edit.setPlaceholderText("YYYY-MM-DD")
        form.addRow("Name:", self.name_edit)
        form.addRow("Stock:", self.stock_spin)
        form.addRow("Expiry:", self.expiry_edit)
        layout.addLayout(form)
        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def get_data(self):
        return self.name_edit.text().strip(), int(self.stock_spin.value()), self.expiry_edit.text().strip()
