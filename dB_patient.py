# import db_connector
# import db_log_report
# import mysql.connector
#
#
# # --- Patient CRUD ---
#
# def add_patient(staff_id, name, age, gender, address, contacts):
#     """Adds a new patient record."""
#     conn = db_connector.get_db_connection()
#     if not conn:
#         return False
#
#     try:
#         cursor = db_connector.get_cursor(conn)
#         query = "INSERT INTO Patients (name, age, gender, address, contacts) VALUES (%s, %s, %s, %s, %s)"
#         cursor.execute(query, (name, age, gender, address, contacts))
#         conn.commit()
#
#         new_patient_id = cursor.lastrowid
#         db_log_report.log_action(staff_id, "Patient Added", f"Patient: {name} (ID: {new_patient_id})")
#         return True
#     except mysql.connector.Error as err:
#         print(f"Error adding patient: {err}")
#         conn.rollback()
#         return False
#     finally:
#         if conn and conn.is_connected():
#             conn.close()
#
#
# def get_all_patients():
#     """Retrieves all patient records."""
#     conn = db_connector.get_db_connection()
#     if not conn:
#         return []
#     try:
#         cursor = db_connector.get_cursor(conn, dictionary=True)
#         cursor.execute("SELECT patient_id, name, age, gender, address, contacts FROM Patients ORDER BY patient_id DESC")
#         return cursor.fetchall()
#     except mysql.connector.Error as err:
#         print(f"Error fetching patients: {err}")
#         return []
#     finally:
#         if conn and conn.is_connected():
#             conn.close()
#
#
# # --- Prescription CRUD ---
#
# def add_prescription(staff_id, patient_id, medicine_id, dosage_details, quantity_dispensed):
#     """Records a new prescription and reduces stock."""
#     conn = db_connector.get_db_connection()
#     if not conn:
#         return False
#
#     try:
#         cursor = db_connector.get_cursor(conn)
#
#         # 1. Add the prescription
#         prescription_query = """
#             INSERT INTO Prescriptions
#             (patient_id, medicine_id, dosage_details, quantity_dispensed, date_prescribed)
#             VALUES (%s, %s, %s, %s, NOW())
#         """
#         cursor.execute(prescription_query, (patient_id, medicine_id, dosage_details, quantity_dispensed))
#
#         # 2. Update the medicine stock (Subtract dispensed quantity)
#         stock_query = "UPDATE Medicines SET stock_level = stock_level - %s WHERE medicine_id = %s"
#         cursor.execute(stock_query, (quantity_dispensed, medicine_id))
#
#         conn.commit()
#         db_log_report.log_action(staff_id, "Prescription Issued",
#                           f"Patient ID: {patient_id}, Med ID: {medicine_id}, Qty: {quantity_dispensed}")
#         return True
#     except mysql.connector.Error as err:
#         # Note: If stock_level drops below zero (NOT NULL constraint), this transaction will fail.
#         print(f"Error adding prescription/updating stock: {err}")
#         conn.rollback()
#         return False
#     finally:
#         if conn and conn.is_connected():
#             conn.close()
#
#
# def get_patient_history(patient_id):
#     """Retrieves all prescriptions for a specific patient."""
#     conn = db_connector.get_db_connection()
#     if not conn:
#         return []
#     try:
#         cursor = db_connector.get_cursor(conn, dictionary=True)
#         query = """
#             SELECT
#                 p.date_prescribed,
#                 p.dosage_details,
#                 p.quantity_dispensed,
#                 m.medicine_name
#             FROM Prescriptions p
#             JOIN Medicines m ON p.medicine_id = m.medicine_id
#             WHERE p.patient_id = %s
#             ORDER BY p.date_prescribed DESC
#         """
#         cursor.execute(query, (patient_id,))
#         return cursor.fetchall()
#     except mysql.connector.Error as err:
#         print(f"Error fetching patient history: {err}")
#         return []
#     finally:
#         if conn and conn.is_connected():
#             conn.close()