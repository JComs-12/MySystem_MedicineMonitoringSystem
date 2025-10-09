# import bcrypt
# import db_connector
# import mysql.connector
#
#
# # --- Password Hashing Function ---
#
# def hash_password(password):
#     """Generates a salt and hashes the password."""
#     # bcrypt salt is 16 bytes. Hashing iterations are included in the salt.
#     return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
#
#
# def check_password(password, hashed_password):
#     """Checks a plain-text password against the stored hash."""
#     return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))
#
#
# # --- CRUD and Authentication Functions ---
#
# def authenticate_user(username, password):
#     """
#     Checks username and password against the database.
#     Returns (staff_id, name, role) on success, or None on failure.
#     """
#     conn = db_connector.get_db_connection()
#     if not conn:
#         return None
#
#     try:
#         cursor = conn.cursor(dictionary=True)
#         # Assuming your username column is 'name' and password hash is 'password_hash'
#         query = "SELECT staff_id, name, role, password_hash FROM Staff WHERE name = %s"
#         cursor.execute(query, (username,))
#         user = cursor.fetchone()
#
#         if user and check_password(password, user['password_hash']):
#             # Successful login
#             return user['staff_id'], user['name'], user['role']
#         else:
#             # Failed login
#             return None
#
#     except mysql.connector.Error as err:
#         print(f"Error during authentication: {err}")
#         return None
#     finally:
#         if conn and conn.is_connected():
#             conn.close()
#
#
# def add_staff(name, gender, role, raw_password):
#     """Adds a new staff/admin record to the database."""
#     conn = db_connector.get_db_connection()
#     if not conn:
#         return False
#
#     password_hash = hash_password(raw_password)
#
#     try:
#         cursor = conn.cursor()
#         query = """
#             INSERT INTO Staff (name, gender, role, password_hash)
#             VALUES (%s, %s, %s, %s)
#         """
#         cursor.execute(query, (name, gender, role, password_hash))
#         conn.commit()
#         return True
#     except mysql.connector.Error as err:
#         print(f"Error adding staff: {err}")
#         conn.rollback()
#         return False
#     finally:
#         if conn and conn.is_connected():
#             conn.close()
#
#
# def get_all_staff():
#     """Retrieves all staff/admin records for the admin panel."""
#     conn = db_connector.get_db_connection()
#     if not conn:
#         return []
#
#     try:
#         # dictionary=True returns results as a list of dictionaries (easy to use in Python)
#         cursor = conn.cursor(dictionary=True)
#         query = "SELECT staff_id, name, gender, role FROM staff ORDER BY staff_id"
#         cursor.execute(query)
#         return cursor.fetchall()
#     except mysql.connector.Error as err:
#         print(f"Error fetching staff: {err}")
#         return []
#     finally:
#         if conn and conn.is_connected():
#             conn.close()
#
# # Note: You would also need functions for update_staff and delete_staff.