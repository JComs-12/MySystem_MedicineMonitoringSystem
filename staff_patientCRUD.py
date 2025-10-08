from PyQt5 import QtWidgets, QtCore
from datetime import datetime

def _to_str(x):
    return "" if x is None else str(x)

def append_patient_row(table: QtWidgets.QTableWidget, rec: dict):
    r = table.rowCount()
    table.insertRow(r)
    table.setItem(r, 0, QtWidgets.QTableWidgetItem(_to_str(rec.get("name", ""))))
    table.setItem(r, 1, QtWidgets.QTableWidgetItem(_to_str(rec.get("age", ""))))
    table.setItem(r, 2, QtWidgets.QTableWidgetItem(_to_str(rec.get("sex", ""))))
    table.setItem(r, 3, QtWidgets.QTableWidgetItem(_to_str(rec.get("status", ""))))
    table.setItem(r, 4, QtWidgets.QTableWidgetItem(_to_str(rec.get("diagnosis", ""))))
    table.setItem(r, 5, QtWidgets.QTableWidgetItem(_to_str(rec.get("medicine", ""))))
    table.setItem(r, 6, QtWidgets.QTableWidgetItem(_to_str(rec.get("created_at", ""))))

def refresh_table(panel):
    panel.table.setRowCount(0)
    for rec in panel.patients:
        append_patient_row(panel.table, rec)

    # keep table full width
    panel.table.horizontalHeader().setStretchLastSection(True)
    panel.table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)

def add_patient(panel, data: dict):
    try:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        rec = {
            "name": data.get("name", "").strip(),
            "age": str(data.get("age", "")),   # store as string to avoid crash
            "sex": data.get("sex", ""),
            "address": data.get("address", ""),
            "contact": data.get("contact", ""),
            "diagnosis": data.get("diagnosis", ""),
            "medicine": data.get("medicine", ""),
            "dosage": data.get("dosage", ""),
            "status": data.get("status", "Active"),
            "created_at": now,
            "updated_at": now
        }
        panel.patients.append(rec)
        refresh_table(panel)
        QtWidgets.QMessageBox.information(panel, "Added", "Patient added successfully!")
    except Exception as e:
        QtWidgets.QMessageBox.critical(panel, "Error", f"Failed to add patient:\n{e}")

def update_patient(panel, idx: int, data: dict):
    if idx is None or idx < 0 or idx >= len(panel.patients):
        QtWidgets.QMessageBox.warning(panel, "Edit Error", "No patient is being edited.")
        return

    try:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        rec = panel.patients[idx]
        rec.update({
            "name": data.get("name", rec.get("name", "")),
            "age": str(data.get("age", rec.get("age", ""))),
            "sex": data.get("sex", rec.get("sex", "")),
            "address": data.get("address", rec.get("address", "")),
            "contact": data.get("contact", rec.get("contact", "")),
            "diagnosis": data.get("diagnosis", rec.get("diagnosis", "")),
            "medicine": data.get("medicine", rec.get("medicine", "")),
            "dosage": data.get("dosage", rec.get("dosage", "")),
            "status": data.get("status", rec.get("status", "Active")),
            "updated_at": now
        })
        refresh_table(panel)
        QtWidgets.QMessageBox.information(panel, "Saved", "Patient updated successfully!")
    except Exception as e:
        QtWidgets.QMessageBox.critical(panel, "Error", f"Failed to update patient:\n{e}")

def delete_patient(panel, idx: int):
    if idx is None or idx < 0 or idx >= len(panel.patients):
        QtWidgets.QMessageBox.warning(panel, "Selection Error", "Please select a patient to delete.")
        return

    rec = panel.patients[idx]
    reply = QtWidgets.QMessageBox.question(
        panel, "Confirm Delete",
        f"Delete patient '{rec.get('name')}'?",
        QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
        QtWidgets.QMessageBox.No
    )
    if reply == QtWidgets.QMessageBox.Yes:
        panel.patients.pop(idx)
        refresh_table(panel)
        QtWidgets.QMessageBox.information(panel, "Deleted", "Patient deleted successfully!")

def search_patient(panel, query: str):
    q = str(query).strip().lower()
    if not q:
        refresh_table(panel)
        return

    filtered = [rec for rec in panel.patients if q in str(rec.get("name", "")).lower()]
    panel.table.setRowCount(0)
    for rec in filtered:
        append_patient_row(panel.table, rec)

    # keep table full width
    panel.table.horizontalHeader().setStretchLastSection(True)
    panel.table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)