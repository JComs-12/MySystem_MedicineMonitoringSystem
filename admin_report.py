from PyQt5 import QtWidgets, QtGui, QtCore
import csv
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
import datetime


class AdminReport(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        layout = QtWidgets.QVBoxLayout(self)

        # Title
        title = QtWidgets.QLabel("Reports Section")
        title.setFont(QtGui.QFont("Serif", 20, QtGui.QFont.Bold))
        title.setAlignment(QtCore.Qt.AlignCenter)
        title.setStyleSheet("color: firebrick; margin: 15px;")
        layout.addWidget(title)

        # Table for generated report
        self.table = QtWidgets.QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Report Type", "Details", "Date"])
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)



        # Buttons row
        btn_layout = QtWidgets.QHBoxLayout()

        self.btn_generate = QtWidgets.QPushButton("Generate Report")
        self.btn_pdf = QtWidgets.QPushButton("Export PDF")
        self.btn_csv = QtWidgets.QPushButton("Export CSV")
        self.btn_refresh = QtWidgets.QPushButton("Refresh")

        for btn in [self.btn_generate, self.btn_pdf, self.btn_csv, self.btn_refresh]:
            btn.setFont(QtGui.QFont("Serif", 14, QtGui.QFont.Bold))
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

        # ===== Recent Reports Table =====
        recent_label = QtWidgets.QLabel("Recent Reports")
        recent_label.setFont(QtGui.QFont("Serif", 16, QtGui.QFont.Bold))
        recent_label.setAlignment(QtCore.Qt.AlignCenter)
        recent_label.setStyleSheet("color: firebrick; margin-top: 20px;")
        layout.addWidget(recent_label)

        self.recent_table = QtWidgets.QTableWidget()
        self.recent_table.setColumnCount(3)
        self.recent_table.setHorizontalHeaderLabels(["Report Type", "Details", "Date"])
        self.recent_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.recent_table)

        layout.addStretch(1)

        # Connect buttons
        self.btn_generate.clicked.connect(self.generate_report)
        self.btn_refresh.clicked.connect(self.refresh_table)
        self.btn_csv.clicked.connect(self.export_csv)
        self.btn_pdf.clicked.connect(self.export_pdf)

    # ------------------ Generate sample report ------------------
    def generate_report(self):
        self.table.setRowCount(0)  # clear current report
        today = datetime.date.today().strftime("%Y-%m-%d")

        sample_data = [
            ("Low Stock", "Paracetamol stock below 10", today),
            ("Expired Soon", "Vitamin C expiring within 30 days", today),
            ("Out of Stock", "Ibuprofen not available", today),
        ]

        # Fill top table
        for row_data in sample_data:
            row = self.table.rowCount()
            self.table.insertRow(row)
            for col, val in enumerate(row_data):
                item = QtWidgets.QTableWidgetItem(val)
                item.setTextAlignment(QtCore.Qt.AlignCenter)
                self.table.setItem(row, col, item)

            # Apply color themes based on report type
            report_type = row_data[0].lower()
            if "low stock" in report_type:
                self._color_row(self.table, row, "#fff3cd")  # light yellow
            elif "expired" in report_type:
                self._color_row(self.table, row, "#f8d7da")  # light red/pink
            elif "out of stock" in report_type:
                self._color_row(self.table, row, "#f5c6cb")  # darker red

        # Append to Recent Reports (history)
        for row_data in sample_data:
            row = self.recent_table.rowCount()
            self.recent_table.insertRow(row)
            for col, val in enumerate(row_data):
                item = QtWidgets.QTableWidgetItem(val)
                item.setTextAlignment(QtCore.Qt.AlignCenter)
                self.recent_table.setItem(row, col, item)

            # Same color coding for history
            report_type = row_data[0].lower()
            if "low stock" in report_type:
                self._color_row(self.recent_table, row, "#fff3cd")
            elif "expired" in report_type:
                self._color_row(self.recent_table, row, "#f8d7da")
            elif "out of stock" in report_type:
                self._color_row(self.recent_table, row, "#f5c6cb")

        QtWidgets.QMessageBox.information(self, "Report Generated", "Reports have been generated successfully.")

    # ------------------ Refresh current table ------------------
    def refresh_table(self):
        self.table.setRowCount(0)
        QtWidgets.QMessageBox.information(self, "Refreshed", "Current report table cleared. History is preserved.")

    # ------------------ Export to CSV ------------------
    def export_csv(self):
        path, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Save CSV", "", "CSV Files (*.csv)")
        if not path:
            return

        with open(path, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            headers = ["Report Type", "Details", "Date"]
            writer.writerow(headers)

            for row in range(self.table.rowCount()):
                row_data = [self.table.item(row, col).text() for col in range(self.table.columnCount())]
                writer.writerow(row_data)

        QtWidgets.QMessageBox.information(self, "Exported", f"Reports successfully exported to {path}")

    # ------------------ Export to PDF ------------------
    def export_pdf(self):
        path, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Save PDF", "", "PDF Files (*.pdf)")
        if not path:
            return

        doc = SimpleDocTemplate(path, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []

        story.append(Paragraph("Telecare System - Reports", styles['Title']))
        story.append(Spacer(1, 12))

        data = [["Report Type", "Details", "Date"]]
        for row in range(self.table.rowCount()):
            row_data = [self.table.item(row, col).text() for col in range(self.table.columnCount())]
            data.append(row_data)

        table = Table(data)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
            ("BACKGROUND", (0, 1), (-1, -1), colors.beige),
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ]))

        story.append(table)
        doc.build(story)

        QtWidgets.QMessageBox.information(self, "Exported", f"Reports successfully exported to {path}")

    # ------------------ Helper to color table rows ------------------
    def _color_row(self, table, row, color):
        for col in range(table.columnCount()):
            item = table.item(row, col)
            if item:
                item.setBackground(QtGui.QColor(color))


# Manual test
if __name__ == "__main__":
    import sys
    app = QtWidgets.QApplication(sys.argv)
    win = AdminReport()
    win.show()
    sys.exit(app.exec_())
