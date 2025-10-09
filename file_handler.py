import csv
import os

# Define the file path
USER_FILE = 'users.csv'
FIELDNAMES = ["username", "password", "role", "gender"]  # Order of columns in the CSV


def load_users():
    """Loads all user records from the CSV file."""
    users = []
    # Create the file with a header if it doesn't exist
    if not os.path.exists(USER_FILE):
        _write_users(users, create_file=True)
        return users

    try:
        with open(USER_FILE, mode='r', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                # Basic check to ensure the row is complete
                if all(key in row for key in FIELDNAMES):
                    users.append(row)
    except Exception as e:
        print(f"Error loading user file: {e}")
        # In a real app, you'd show a critical error here.

    return users


def _write_users(users, create_file=False):
    """Internal function to overwrite the entire CSV file with the current list of users."""
    try:
        # 'w' mode will create the file if it doesn't exist or overwrite it
        with open(USER_FILE, mode='w', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            writer.writeheader()  # Write the header row
            writer.writerows(users)  # Write all user records
    except Exception as e:
        print(f"Error writing user file: {e}")
        # Consider adding a QMessageBox here for critical write errors


def save_users(users):
    """Public function to save all users to the CSV file."""
    _write_users(users)


def initialize_admin():
    """Ensures a default admin account exists if the file is empty."""
    users = load_users()
    if not any(user['role'] == 'admin' for user in users):
        # Default Admin is created if no admin exists
        default_admin = {
            "username": "admin",
            "password": "123",  # Note: Use a strong hash in production!
            "role": "admin",
            "gender": "Male"
        }
        users.insert(0, default_admin)  # Add admin as the first record
        save_users(users)

    return users


# Call initialization on import to ensure the admin exists
INITIAL_USER_DATA = initialize_admin()