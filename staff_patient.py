from PyQt5 import QtWidgets, QtGui, QtCore
from datetime import datetime
import staff_patientCRUD as crud
import staff_patientDATA as patient_data

class PatientDetailDialog(QtWidgets.QDialog):
    data_changed = QtCore.pyqtSignal()
    """Dialog showing full patient info and allowing editing/saving."""
    def __init__(self, parent=None, record=None, medicines=None):
        super().__init__(parent)
        self.setWindowTitle("Patient Details")
        self.setModal(True)
        self.setMinimumSize(600, 360)
        self.record = record or {}
        self.medicines = medicines or []

        layout = QtWidgets.QVBoxLayout(self)

        form = QtWidgets.QFormLayout()
        self.name_edit = QtWidgets.QLineEdit(self.record.get("name", ""))
        self.age_spin = QtWidgets.QSpinBox()
        self.age_spin.setRange(0, 150)
        self.age_spin.setValue(self.record.get("age", 0))

        sex_group = QtWidgets.QHBoxLayout()
        self.sex_m = QtWidgets.QRadioButton("Male")
        self.sex_f = QtWidgets.QRadioButton("Female")
        self.sex_o = QtWidgets.QRadioButton("Other")
        sex_group.addWidget(self.sex_m)
        sex_group.addWidget(self.sex_f)
        sex_group.addWidget(self.sex_o)
        sex_widget = QtWidgets.QWidget()
        sex_widget.setLayout(sex_group)

        sex_val = self.record.get("sex", "")
        if sex_val == "Male":
            self.sex_m.setChecked(True)
        elif sex_val == "Female":
            self.sex_f.setChecked(True)
        else:
            self.sex_o.setChecked(True)

        self.address_edit = QtWidgets.QLineEdit(self.record.get("address", ""))
        self.contact_edit = QtWidgets.QLineEdit(self.record.get("contact", ""))
        self.symptoms_edit = QtWidgets.QTextEdit(self.record.get("symptoms", ""))
        self.symptoms_edit.setPlaceholderText("Enter patient's symptoms/concerns...")
        self.status_combo = QtWidgets.QComboBox()
        self.status_combo.addItems(["Active", "Discharged", "Under Observation"])
        status_idx = self.status_combo.findText(self.record.get("status", "Active"))
        if status_idx >= 0:
            self.status_combo.setCurrentIndex(status_idx)

        form.addRow("Name:", self.name_edit)
        form.addRow("Age:", self.age_spin)
        form.addRow("Sex:", sex_widget)
        form.addRow("Address:", self.address_edit)
        form.addRow("Contact:", self.contact_edit)
        form.addRow("Symptoms:", self.symptoms_edit)
        form.addRow("Status:", self.status_combo)
        layout.addLayout(form)

        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        btns.accepted.connect(self.validate_and_accept)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def validate_and_accept(self):
        if not self.name_edit.text().strip() or self.age_spin.value() == 0 or not self.address_edit.text().strip() or not self.contact_edit.text().strip() or not self.symptoms_edit.toPlainText().strip():
            QtWidgets.QMessageBox.warning(self, "Input Error", "Please fill all required fields.")
            return
        self.accept()

    def get_data(self):
        sex = "Male" if self.sex_m.isChecked() else "Female" if self.sex_f.isChecked() else "Other"
        return {
            "name": self.name_edit.text().strip(),
            "age": int(self.age_spin.value()),
            "sex": sex,
            "address": self.address_edit.text().strip(),
            "contact": self.contact_edit.text().strip(),
            "symptoms": self.symptoms_edit.toPlainText().strip(),
            "status": self.status_combo.currentText()
        }

class StaffPatientPanel(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        self.patients = patient_data.patients
        self.medicines_list = []

        layout = QtWidgets.QVBoxLayout(self)

        # Title
        title = QtWidgets.QLabel("Patient Records (Staff)")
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
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["Name", "Age", "Sex", "Status", "Address", "Contact", "Symptoms"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        layout.addWidget(self.table, 1)

        # Buttons
        btn_layout = QtWidgets.QHBoxLayout()
        self.add_btn = QtWidgets.QPushButton("Add Patient")
        self.edit_btn = QtWidgets.QPushButton("Edit Selected")
        self.delete_btn = QtWidgets.QPushButton("Delete Selected")
        for btn in [self.add_btn, self.edit_btn, self.delete_btn]:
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
        self.add_btn.clicked.connect(self._add_patient)
        self.edit_btn.clicked.connect(self._edit_selected_patient)
        self.delete_btn.clicked.connect(self._delete_selected_patient)

    def _load_patients_from_db(self):
        crud.refresh_table(self)
        QtWidgets.QMessageBox.information(self, "Load Complete",
                                        f"Loaded {len(self.patients)} patient records from database.")

    def _search_patient(self):
        query = self.search_input.text().strip().lower()
        if not query:
            crud.refresh_table(self)
        else:
            crud.search_patient(self, query)

    def _add_patient(self):
        dlg = PatientDetailDialog(parent=self)
        if dlg.exec_() == QtWidgets.QDialog.Accepted:
            data = dlg.get_data()
            crud.add_patient(self, data)

    def _edit_selected_patient(self):
        idx = self.table.currentRow()
        if idx < 0:
            QtWidgets.QMessageBox.warning(self, "No Selection", "Please select a patient to edit.")
            return
        rec = self.patients[idx]
        dlg = PatientDetailDialog(parent=self, record=rec)
        if dlg.exec_() == QtWidgets.QDialog.Accepted:
            data = dlg.get_data()
            crud.update_patient(self, idx, data)

    def _delete_selected_patient(self):
        idx = self.table.currentRow()
        if idx < 0:
            QtWidgets.QMessageBox.warning(self, "No Selection", "Please select a patient to delete.")
            return
        crud.delete_patient(self, idx)