# import db_connector
# from datetime import datetime
# import mysql.connector
#
#
# def log_action(staff_id, action, details=""):
#     """
#     Records an action into the Log table.
#
#     Args:
#         staff_id (int or None): The ID of the user performing the action (Can be None due to SET NULL).
#         action (str): A brief description of the action (e.g., "Patient Added").
#         details (str): Additional details (e.g., patient name, medicine ID).
#     """
#     conn = db_connector.get_db_connection()
#     if not conn:
#         return False
#
#     try:
#         cursor = db_connector.get_cursor(conn)
#         # Log_date is automatically set to the current time
#         query = """
#             INSERT INTO Log (staff_id, action, details)
#             VALUES (%s, %s, %s)
#         """
#         # staff_id is nullable, so we pass it directly
#         cursor.execute(query, (staff_id, action, details))
#         conn.commit()
#         return True
#     except mysql.connector.Error as err:
#         print(f"Error logging action: {err}")
#         conn.rollback()
#         return False
#     finally:
#         if conn and conn.is_connected():
#             conn.close()
#
#
# def get_all_logs():
#     """Retrieves all log records, joining with Staff for the user's name."""
#     conn = db_connector.get_db_connection()
#     if not conn:
#         return []
#
#     try:
#         cursor = db_connector.get_cursor(conn, dictionary=True)
#         # Uses LEFT JOIN to include logs even if the staff_id is NULL (from SET NULL)
#         query = """
#             SELECT
#                 l.log_id,
#                 l.log_date,
#                 COALESCE(s.name, 'Deleted User') AS user_name,
#                 l.action,
#                 l.details
#             FROM Log l
#             LEFT JOIN Staff s ON l.staff_id = s.staff_id
#             ORDER BY l.log_date DESC
#         """
#         cursor.execute(query)
#         return cursor.fetchall()
#     except mysql.connector.Error as err:
#         print(f"Error fetching logs: {err}")
#         return []
#     finally:
#         if conn and conn.is_connected():
#             conn.close()