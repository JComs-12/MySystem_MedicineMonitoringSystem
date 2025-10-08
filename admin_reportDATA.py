# admin_reportDATA.py
# soon to be used for database and function for report

import csv
from datetime import datetime

# ================= Dummy Report Data =================
# Pretend this is coming from your database
REPORTS = [
    {"date": "2025-09-01", "category": "Antibiotics", "medicine": "Amoxicillin", "quantity": 30},
    {"date": "2025-09-02", "category": "Painkiller", "medicine": "Paracetamol", "quantity": 50},
    {"date": "2025-09-03", "category": "Vitamins", "medicine": "Vitamin C", "quantity": 20},
    {"date": "2025-09-04", "category": "Antibiotics", "medicine": "Azithromycin", "quantity": 10},
    {"date": "2025-09-05", "category": "Painkiller", "medicine": "Ibuprofen", "quantity": 15},
]


# ================= Functions =================

def get_reports(start_date=None, end_date=None):
    """
    Fetch reports filtered by date range.
    If no date range is provided, return all reports.
    """
    if not start_date or not end_date:
        return REPORTS

    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
    except Exception:
        return REPORTS  # fallback if wrong date format

    filtered = [
        r for r in REPORTS
        if start <= datetime.strptime(r["date"], "%Y-%m-%d") <= end
    ]
    return filtered


def export_to_csv(file_path, data):
    """
    Export given report data to CSV.
    """
    if not data:
        return False

    keys = data[0].keys()
    with open(file_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(data)
    return True


def export_to_pdf(file_path, data):
    """
    Export given report data to PDF.
    (Placeholder - later we’ll implement with ReportLab when database is ready)
    """
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas

        c = canvas.Canvas(file_path, pagesize=A4)
        width, height = A4

        c.setFont("Helvetica-Bold", 14)
        c.drawString(200, height - 50, "Telecare - Report Summary")

        c.setFont("Helvetica", 11)
        y = height - 100
        for row in data:
            text = f"{row['date']} | {row['category']} | {row['medicine']} | Qty: {row['quantity']}"
            c.drawString(50, y, text)
            y -= 20
            if y < 50:
                c.showPage()
                y = height - 100

        c.save()
        return True
    except Exception as e:
        print("PDF export failed:", e)
        return False


# ================= For Quick Testing =================
if __name__ == "__main__":
    # Example: Fetch all reports
    print("All Reports:", get_reports())

    # Example: Filter by date range
    print("Filtered Reports:", get_reports("2025-09-02", "2025-09-04"))

    # Example: Export to CSV
    export_to_csv("sample_reports.csv", REPORTS)

    # Example: Export to PDF
    export_to_pdf("sample_reports.pdf", REPORTS)
