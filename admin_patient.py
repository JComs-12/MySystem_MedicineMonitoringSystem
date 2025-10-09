from PyQt5 import QtWidgets, QtGui, QtCore
from datetime import datetime
import staff_patientDATA as patient_data

class AdminPatientDetailDialog(QtWidgets.QDialog):
    def __init__(self, parent=None, record=None, medicines=None):
        super().__init__(parent)
        self.setWindowTitle("Patient Diagnosis")
        self.setModal(True)
        self.setMinimumSize(600, 400)
        self.record = record or {}
        self.medicines = medicines or []

        layout = QtWidgets.QVBoxLayout(self)

        form = QtWidgets.QFormLayout()
        self.name_label = QtWidgets.QLabel(self.record.get("name", "N/A"))
        self.name_label.setFont(QtGui.QFont("Serif", 12, QtGui.QFont.Bold))
        form.addRow("Name:", self.name_label)

        self.symptoms_label = QtWidgets.QLabel(self.record.get("symptoms", "N/A"))
        form.addRow("Symptoms:", self.symptoms_label)

        self.diagnosis_edit = QtWidgets.QLineEdit(self.record.get("diagnosis", ""))
        form.addRow("Diagnosis:", self.diagnosis_edit)

        self.medicine_combo = QtWidgets.QComboBox()
        self.medicine_combo.addItems(self.medicines)
        if self.record.get("medicine"):
            idx = self.medicine_combo.findText(self.record.get("medicine"))
            if idx >= 0:
                self.medicine_combo.setCurrentIndex(idx)
        form.addRow("Medicine:", self.medicine_combo)

        self.dosage_edit = QtWidgets.QLineEdit(self.record.get("dosage", ""))
        form.addRow("Dosage:", self.dosage_edit)

        self.status_combo = QtWidgets.QComboBox()
        self.status_combo.addItems(["Active", "Discharged", "Under Observation"])
        status_idx = self.status_combo.findText(self.record.get("status", "Active"))
        if status_idx >= 0:
            self.status_combo.setCurrentIndex(status_idx)
        form.addRow("Status:", self.status_combo)

        layout.addLayout(form)

        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        btns.accepted.connect(self.validate_and_accept)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def validate_and_accept(self):
        if not self.diagnosis_edit.text().strip() or self.medicine_combo.currentText() == "" or not self.dosage_edit.text().strip():
            QtWidgets.QMessageBox.warning(self, "Input Error", "Please fill all required fields.")
            return
        self.accept()

    def get_data(self):
        return {
            "diagnosis": self.diagnosis_edit.text().strip(),
            "medicine": self.medicine_combo.currentText(),
            "dosage": self.dosage_edit.text().strip(),
            "status": self.status_combo.currentText()
        }

class AdminPatientPanel(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        self.patients = patient_data.patients
        self.medicines_list = ["Paracetamol", "Amoxicillin", "Vitamin C"]

        layout = QtWidgets.QVBoxLayout(self)

        # Title
        title = QtWidgets.QLabel("Patient Records (Admin)")
        title.setFont(QtGui.QFont("Serif", 20, QtGui.QFont.Bold))
        title.setAlignment(QtCore.Qt.AlignCenter)
        title.setStyleSheet("color: firebrick; margin: 15px;")
        layout.addWidget(title)

        # Search/Filter Area
        search_frame = QtWidgets.QFrame()
        search_layout = QtWidgets.QHBoxLayout(search_frame)
        self.search_input = QtWidgets.QLineEdit()
        self.search_input.setPlaceholderText("Search by patient name...")
        self.search_input.textChanged.connect(self._search_patient)

        self.btn_refresh = QtWidgets.QPushButton("Refresh")
        self.btn_refresh.clicked.connect(self._load_patients_from_db)

        search_layout.addWidget(self.search_input, 1)
        search_layout.addWidget(self.btn_refresh)
        layout.addWidget(search_frame)

        # Patient Table
        self.table = QtWidgets.QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Name", "Symptoms", "Diagnosis", "Medicine", "Dosage", "Status"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        layout.addWidget(self.table, 1)

        # Buttons
        btn_layout = QtWidgets.QHBoxLayout()
        self.edit_btn = QtWidgets.QPushButton("Update Diagnosis")
        self.delete_btn = QtWidgets.QPushButton("Delete Patient")
        for btn in [self.edit_btn, self.delete_btn]:
            btn.setFont(QtGui.QFont("Serif", 12, QtGui.QFont.Bold))
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #e3e3e3;
                    border-radius: 8px;
                    padding: 8px;
                }
                QPushButton:hover {
                    background-color: #cfcfcf;
                }
            """)
            btn_layout.addWidget(btn)
        layout.addLayout(btn_layout)

        # Connections
        self.edit_btn.clicked.connect(self._update_selected_patient)
        self.delete_btn.clicked.connect(self._delete_selected_patient)

    def _load_patients_from_db(self):
        self._refresh_table()
        QtWidgets.QMessageBox.information(self, "Load Complete",
                                        f"Loaded {len(self.patients)} patient records from database.")

    def _refresh_table(self, display_list=None):
        if display_list is None:
            display_list = self.patients
        self.table.setRowCount(0)
        for rec in display_list:
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QtWidgets.QTableWidgetItem(rec.get("name", "")))
            self.table.setItem(row, 1, QtWidgets.QTableWidgetItem(rec.get("symptoms", "")))
            self.table.setItem(row, 2, QtWidgets.QTableWidgetItem(rec.get("diagnosis", "")))
            self.table.setItem(row, 3, QtWidgets.QTableWidgetItem(rec.get("medicine", "")))
            self.table.setItem(row, 4, QtWidgets.QTableWidgetItem(rec.get("dosage", "")))
            self.table.setItem(row, 5, QtWidgets.QTableWidgetItem(rec.get("status", "")))

    def _search_patient(self):
        query = self.search_input.text().strip().lower()
        if not query:
            display_list = self.patients
        else:
            display_list = [rec for rec in self.patients if query in str(rec.get("name", "")).lower()]
        self._refresh_table(display_list)

    def _update_selected_patient(self):
        idx = self.table.currentRow()
        if idx < 0:
            QtWidgets.QMessageBox.warning(self, "No Selection", "Please select a patient to diagnose/update.")
            return
        rec = self.patients[idx]
        dlg = AdminPatientDetailDialog(parent=self, record=rec, medicines=self.medicines_list)
        if dlg.exec_() == QtWidgets.QDialog.Accepted:
            data = dlg.get_data()
            self.patients[idx].update(data)
            self._refresh_table()
            QtWidgets.QMessageBox.information(self, "Success", "Patient updated successfully!")

    def _delete_selected_patient(self):
        idx = self.table.currentRow()
        if idx < 0:
            QtWidgets.QMessageBox.warning(self, "No Selection", "Please select a patient to delete.")
            return
        reply = QtWidgets.QMessageBox.question(
            self, "Confirm Delete",
            f"Delete patient '{self.patients[idx].get('name')}'?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No
        )
        if reply == QtWidgets.QMessageBox.Yes:
            self.patients.pop(idx)
            self._refresh_table()
            QtWidgets.QMessageBox.information(self, "Success", "Patient deleted successfully!")