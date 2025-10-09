# import db_connector
# import db_log_report
# import mysql.connector
#
#
# # --- Category CRUD ---
#
# def get_all_categories():
#     conn = db_connector.get_db_connection()
#     if not conn:
#         return []
#     try:
#         cursor = db_connector.get_cursor(conn, dictionary=True)
#         cursor.execute("SELECT category_id, category_name FROM inventory_categories ORDER BY category_name")
#         rows = cursor.fetchall()
#         print(rows)
#         return rows
#     except mysql.connector.Error as err:
#         print(f"Error fetching categories: {err}")
#         return []
#     finally:
#         if conn and conn.is_connected():
#             conn.close()
#
#
#
# # --- Medicine CRUD ---
#
# def get_all_medicines():
#     """Retrieves all medicines, including category name."""
#     conn = db_connector.get_db_connection()
#     if not conn:
#         return []
#     try:
#         cursor = db_connector.get_cursor(conn, dictionary=True)
#         query = """
#             SELECT
#                 m.medicine_id, m.medicine_name, m.stock_level, m.expiry_date,
#                 c.category_name, m.category_id
#             FROM Medicines m
#             JOIN InventoryCategories c ON m.category_id = c.category_id
#             ORDER BY m.medicine_name
#         """
#         cursor.execute(query)
#         return cursor.fetchall()
#     except mysql.connector.Error as err:
#         print(f"Error fetching medicines: {err}")
#         return []
#     finally:
#         if conn and conn.is_connected():
#             conn.close()
#
#
# def update_medicine_stock(staff_id, medicine_id, new_stock_level, expiry_date):
#     """Updates the stock level and expiry date for a medicine."""
#     conn = db_connector.get_db_connection()
#     if not conn:
#         return False
#
#     try:
#         cursor = db_connector.get_cursor(conn)
#         query = """
#             UPDATE Medicines
#             SET stock_level = %s, expiry_date = %s
#             WHERE medicine_id = %s
#         """
#         cursor.execute(query, (new_stock_level, expiry_date, medicine_id))
#         conn.commit()
#         db_log_report.log_action(staff_id, "Stock Updated", f"Medicine ID: {medicine_id}, New Stock: {new_stock_level}")
#         return True
#     except mysql.connector.Error as err:
#         print(f"Error updating medicine stock: {err}")
#         conn.rollback()
#         return False
#     finally:
#         if conn and conn.is_connected():
#             conn.close()