# staff_patient.py
from PyQt5 import QtWidgets, QtGui, QtCore
from datetime import datetime
import staff_patientCRUD as crud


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
        self.status_combo = QtWidgets.QComboBox()
        self.status_combo.addItems(["Active", "Discharged", "Under Observation"])
        status_idx = self.status_combo.findText(self.record.get("status", "Active"))
        if status_idx >= 0:
            self.status_combo.setCurrentIndex(status_idx)

        self.diagnosis_edit = QtWidgets.QLineEdit(self.record.get("diagnosis", ""))
        self.medicine_combo = QtWidgets.QComboBox()
        self.medicine_combo.setEditable(True)
        self.medicine_combo.addItems(self.medicines)
        if self.record.get("medicine"):
            idx = self.medicine_combo.findText(self.record["medicine"])
            if idx >= 0:
                self.medicine_combo.setCurrentIndex(idx)
            else:
                self.medicine_combo.setEditText(self.record["medicine"])

        self.dosage_edit = QtWidgets.QLineEdit(self.record.get("dosage", ""))

        form.addRow("Name:", self.name_edit)
        form.addRow("Age:", self.age_spin)
        form.addRow("Sex:", sex_widget)
        form.addRow("Address:", self.address_edit)
        form.addRow("Contact No.:", self.contact_edit)
        form.addRow("Status:", self.status_combo)
        form.addRow("Diagnosis:", self.diagnosis_edit)
        form.addRow("Medicine:", self.medicine_combo)
        form.addRow("Dosage / Notes:", self.dosage_edit)

        layout.addLayout(form)

        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Save | QtWidgets.QDialogButtonBox.Cancel)
        btns.accepted.connect(self.save)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def save(self):
        """Validate and accept, writing back into self.record"""
        name = self.name_edit.text().strip()
        if not name:
            QtWidgets.QMessageBox.warning(self, "Input Error", "Name is required.")
            return
        # write back
        self.record["name"] = name
        self.record["age"] = int(self.age_spin.value())
        if self.sex_m.isChecked():
            self.record["sex"] = "Male"
        elif self.sex_f.isChecked():
            self.record["sex"] = "Female"
        else:
            self.record["sex"] = "Other"
        self.record["address"] = self.address_edit.text().strip()
        self.record["contact"] = self.contact_edit.text().strip()
        self.record["status"] = self.status_combo.currentText()
        self.record["diagnosis"] = self.diagnosis_edit.text().strip()
        self.record["medicine"] = self.medicine_combo.currentText().strip()
        self.record["dosage"] = self.dosage_edit.text().strip()
        self.record["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        QtWidgets.QMessageBox.information(self, "Saved", "Patient saved successfully.")
        self.accept()


class StaffPatientPanel(QtWidgets.QWidget):
    def __init__(self, medicines_list=None):
        super().__init__()
        self.setObjectName("StaffPatientPanel")
        self.medicines_list = medicines_list or ["Paracetamol", "Amoxicillin", "Ibuprofen", "Vitamin C"]
        self.patients = []
        self.editing_index = None
        self.form_mode = None
        self._build_ui()
        self._connect_signals()

    def _build_ui(self):
        self.setStyleSheet("")

        main_layout = QtWidgets.QVBoxLayout(self)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(12)

        # ---- Title ----
        title = QtWidgets.QLabel("Patients")
        title.setFont(QtGui.QFont("Serif", 18, QtGui.QFont.Bold))
        title.setAlignment(QtCore.Qt.AlignLeft)
        main_layout.addWidget(title)

        # --- Search bar ---
        self.search_bar = QtWidgets.QLineEdit()
        self.search_bar.setPlaceholderText("Search patient by name...")
        self.search_bar.setFixedHeight(34)
        self.search_bar.setClearButtonEnabled(True)
        # connect to crud.search_patient
        import staff_patientCRUD as crud  # ensure correct module name
        self.search_bar.textChanged.connect(lambda text: crud.search_patient(self, text))

        # add the search bar to layout
        main_layout.addWidget(self.search_bar)

        # ---- Table ----
        self.table = QtWidgets.QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["Name", "Age", "Sex", "Status", "Diagnosis", "Medicine", "Date"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        main_layout.addWidget(self.table, 1)

        # ---- Buttons above form ----
        btn_row = QtWidgets.QHBoxLayout()
        self.add_btn = QtWidgets.QPushButton("Add Patient")
        self.edit_btn = QtWidgets.QPushButton("Edit Selected")
        self.del_btn = QtWidgets.QPushButton("Delete Selected")
        for btn in (self.add_btn, self.edit_btn, self.del_btn):
            btn.setFixedHeight(40)
            btn.setFont(QtGui.QFont("Serif", 12))
            btn_row.addWidget(btn)
        btn_row.addStretch()
        main_layout.addLayout(btn_row)

        # Add patient form (collapsed by default)
        form_frame = QtWidgets.QFrame()
        form_frame.setFrameShape(QtWidgets.QFrame.StyledPanel)
        form_layout = QtWidgets.QFormLayout(form_frame)
        form_layout.setLabelAlignment(QtCore.Qt.AlignRight)

        # ---- Connect search bar to CRUD filter ----
        self.search_bar.textChanged.connect(lambda text: crud.search_patient(self, text))

        self.name_input = QtWidgets.QLineEdit()
        self.age_input = QtWidgets.QSpinBox()
        self.age_input.setRange(0, 150)
        self.sex_widget = QtWidgets.QWidget()
        sex_layout = QtWidgets.QHBoxLayout(self.sex_widget)
        sex_layout.setContentsMargins(0, 0, 0, 0)
        self.sex_m = QtWidgets.QRadioButton("Male")
        self.sex_f = QtWidgets.QRadioButton("Female")
        self.sex_o = QtWidgets.QRadioButton("Other")
        self.sex_m.setChecked(True)
        sex_layout.addWidget(self.sex_m)
        sex_layout.addWidget(self.sex_f)
        sex_layout.addWidget(self.sex_o)

        self.address_input = QtWidgets.QLineEdit()
        self.contact_input = QtWidgets.QLineEdit()
        self.diagnosis_input = QtWidgets.QLineEdit()

        self.medicine_input = QtWidgets.QComboBox()
        self.medicine_input.setEditable(True)
        self.medicine_input.addItems(self.medicines_list)
        self.dosage_input = QtWidgets.QLineEdit()

        self.status_input = QtWidgets.QComboBox()
        self.status_input.addItems(["Active", "Discharged", "Under Observation"])

        form_layout.addRow("Name:", self.name_input)
        form_layout.addRow("Age:", self.age_input)
        form_layout.addRow("Sex:", self.sex_widget)
        form_layout.addRow("Address:", self.address_input)
        form_layout.addRow("Contact No.:", self.contact_input)
        form_layout.addRow("Diagnosis:", self.diagnosis_input)
        form_layout.addRow("Medicine (assign):", self.medicine_input)
        form_layout.addRow("Dosage / Notes:", self.dosage_input)
        form_layout.addRow("Status:", self.status_input)

        # form buttons (Save & Cancel) - ONLY these save/cancel the form
        form_btns = QtWidgets.QHBoxLayout()
        self.save_form_btn = QtWidgets.QPushButton("Save")
        self.cancel_form_btn = QtWidgets.QPushButton("Cancel")
        for b in (self.save_form_btn, self.cancel_form_btn):
            b.setFixedHeight(36)
            b.setFont(QtGui.QFont("Serif", 11))
            form_btns.addWidget(b)
        form_btns.addStretch()
        form_layout.addRow("", form_btns)

        form_frame.setVisible(False)
        self.form_frame = form_frame
        main_layout.addWidget(form_frame)

    def _connect_signals(self):
        self.add_btn.clicked.connect(self._show_add_form)
        self.cancel_form_btn.clicked.connect(self._hide_form)
        self.save_form_btn.clicked.connect(self._save_from_form)
        self.edit_btn.clicked.connect(self._edit_selected_patient)
        self.del_btn.clicked.connect(self._delete_selected_patient)
        self.table.itemDoubleClicked.connect(self._open_detail_for_selected)

    # ----------------- UI helpers -----------------
    def _clear_form_inputs(self):
        self.name_input.clear()
        self.age_input.setValue(0)
        self.sex_m.setChecked(True)
        self.address_input.clear()
        self.contact_input.clear()
        self.diagnosis_input.clear()
        self.medicine_input.setCurrentIndex(0)
        self.dosage_input.clear()
        self.status_input.setCurrentIndex(0)

    def _show_add_form(self):
        """Prepare form for adding a new patient."""
        self._clear_form_inputs()
        self.form_mode = "add"
        self.editing_index = None
        self.edit_btn.setText("Edit Selected")
        self.add_btn.setEnabled(True)
        self.form_frame.setVisible(True)

    def _hide_form(self):
        self.form_frame.setVisible(False)
        self.form_mode = None
        self.editing_index = None
        self.edit_btn.setText("Edit Selected")
        self.add_btn.setEnabled(True)

    def _save_from_form(self):
        """Called when form Save button is clicked (used for both add & edit)."""
        name = self.name_input.text().strip()
        if not name:
            QtWidgets.QMessageBox.warning(self, "Input Error", "Name is required.")
            return
        age = int(self.age_input.value())
        sex = "Male" if self.sex_m.isChecked() else "Female" if self.sex_f.isChecked() else "Other"
        address = self.address_input.text().strip()
        contact = self.contact_input.text().strip()
        diagnosis = self.diagnosis_input.text().strip()
        medicine = self.medicine_input.currentText().strip()
        dosage = self.dosage_input.text().strip()
        status = self.status_input.currentText()

        data = {
            "name": name, "age": age, "sex": sex, "address": address, "contact": contact,
            "diagnosis": diagnosis, "medicine": medicine, "dosage": dosage, "status": status
        }

        if self.form_mode == "add":
            crud.add_patient(self, data)
        elif self.form_mode == "edit":
            if self.editing_index is None:
                QtWidgets.QMessageBox.warning(self, "Edit Error", "No patient is being edited.")
                return
            crud.update_patient(self, self.editing_index, data)
            # exit edit mode
            self.editing_index = None
            self.form_mode = None
            self.edit_btn.setText("Edit Selected")
            self.add_btn.setEnabled(True)
        else:
            # Defensive: default to add
            crud.add_patient(self, data)

        self._clear_form_inputs()
        self.form_frame.setVisible(False)

    # ----------------- selection / edit / delete -----------------
    def _get_selected_index(self):
        row = self.table.currentRow()
        if row < 0:
            return None
        return row

    def _edit_selected_patient(self):
        idx = self._get_selected_index()
        if idx is None:
            QtWidgets.QMessageBox.warning(self, "Selection Error", "Please select a patient to edit.")
            return
        # load data into form for editing
        rec = self.patients[idx]
        self.name_input.setText(rec.get("name", ""))
        self.age_input.setValue(int(rec.get("age", 0)))
        sex = rec.get("sex", "Male")
        if sex == "Male":
            self.sex_m.setChecked(True)
        elif sex == "Female":
            self.sex_f.setChecked(True)
        else:
            self.sex_o.setChecked(True)
        self.address_input.setText(rec.get("address", ""))
        self.contact_input.setText(rec.get("contact", ""))
        self.diagnosis_input.setText(rec.get("diagnosis", ""))
        m = rec.get("medicine", "")
        if m and self.medicine_input.findText(m) == -1:
            self.medicine_input.addItem(m)
        idx_med = self.medicine_input.findText(m)
        if idx_med >= 0:
            self.medicine_input.setCurrentIndex(idx_med)
        self.dosage_input.setText(rec.get("dosage", ""))
        stat_idx = self.status_input.findText(rec.get("status", "Active"))
        if stat_idx >= 0:
            self.status_input.setCurrentIndex(stat_idx)
        # set edit mode
        self.editing_index = idx
        self.form_mode = "edit"
        self.edit_btn.setText("Save Changes")
        self.add_btn.setEnabled(False)
        self.form_frame.setVisible(True)

    def _delete_selected_patient(self):
        idx = self._get_selected_index()
        if idx is None:
            QtWidgets.QMessageBox.warning(self, "Selection Error", "Please select a patient to delete.")
            return
        crud.delete_patient(self, idx)
        # If we were editing that row, cancel edit mode
        if getattr(self, "editing_index", None) is not None:
            if idx == self.editing_index:
                self.editing_index = None
                self.form_mode = None
                self.edit_btn.setText("Edit Selected")
                self.add_btn.setEnabled(True)
                self.form_frame.setVisible(False)
            elif idx < self.editing_index:
                self.editing_index -= 1  # shift index left when a prior row was removed

    def _open_detail_for_selected(self, _item):
        # open detail dialog for the currently selected row
        idx = self.table.currentRow()
        if idx < 0:
            return
        rec = self.patients[idx]
        dlg = PatientDetailDialog(parent=self, record=rec, medicines=self.medicines_list)
        if dlg.exec_() == QtWidgets.QDialog.Accepted:
            # record updated in-place by dialog; refresh table via crud.refresh_table
            crud.refresh_table(self)