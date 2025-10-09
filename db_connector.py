# import mysql.connector
#
# # --- Database Configuration ---
# DB_CONFIG = {
#     "host": "localhost",
#     "user": "root",
#     "password": "",
#     "database": "telecare_db"
# }
#
# def get_db_connection():
#     """Establishes and returns a connection to the MySQL database."""
#     try:
#         conn = mysql.connector.connect(**DB_CONFIG)
#         return conn
#     except mysql.connector.Error as err:
#         print(f"Database Connection Error: {err}")
#         return None
#
# def get_cursor(conn, dictionary=False):
#     """Returns a cursor object for the given connection."""
#     try:
#         if conn is None or not conn.is_connected():
#             raise ConnectionError("Invalid or closed database connection.")
#         return conn.cursor(dictionary=dictionary)
#     except Exception as e:
#         print(f"Error creating cursor: {e}")
#         raise
