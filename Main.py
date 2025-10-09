import sys
from PyQt5 import QtWidgets, QtGui, QtCore
from admins_dashboard import AdminDashboard
from staff_Dashboard import StaffDashboard
import file_handler  # <--- NEW IMPORT


class LoginWindow(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        # Load user data from the file on startup
        self.users_data = file_handler.load_users()  # <--- NEW: Load data from file

        self.setWindowTitle("TeleCare Login")
        self.resize(1100, 600)
        self.setStyleSheet("background-color: lightblue;")

        # ... (rest of the __init__ remains the same) ...
        # ... (removed boilerplate for brevity) ...

    def login_pass(self):
        username = self.username_field.text().strip()
        password = self.password_field.text()

        if not username or not password:
            QtWidgets.QMessageBox.warning(self, "Input Error", "Please enter both username and password.")
            return

        # Authentication using file data <--- LOGIC CHANGE
        authenticated_user = None
        for user in self.users_data:
            if user['username'] == username and user['password'] == password:
                authenticated_user = user
                break

        if authenticated_user:
            role = authenticated_user['role']
            QtWidgets.QMessageBox.information(self, "Login Successful", f"Welcome, {username} ({role.capitalize()})!")

            # Switch dashboards based on the user role
            if role == "admin":
                self.dashboard = AdminDashboard()
                self.dashboard.show()
                self.close()
            elif role == "staff":
                self.dashboard = StaffDashboard()
                self.dashboard.show()
                self.close()
            else:
                QtWidgets.QMessageBox.critical(self, "Login Error", "User role is undefined. Cannot open dashboard.")
        else:
            QtWidgets.QMessageBox.critical(self, "Login Failed", "Invalid username or password! Please try again.")


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec_())