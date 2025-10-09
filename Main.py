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

        # Main layout
        main_layout = QtWidgets.QHBoxLayout(self)
        main_layout.setContentsMargins(40, 40, 40, 40)
        main_layout.setSpacing(40)

        # Left panel (Logo and Title)
        left_panel = QtWidgets.QVBoxLayout()
        left_panel.setSpacing(20)

        # === Logo with circular outline ===
        logo_label = QtWidgets.QLabel()
        # Attempt to load logo.jpg, use a fallback if not found
        try:
            pixmap = QtGui.QPixmap("logo.jpg")
            if pixmap.isNull():
                raise FileNotFoundError
        except FileNotFoundError:
            # Fallback if logo.jpg is missing: creates a gray placeholder
            pixmap = QtGui.QPixmap(250, 250)
            pixmap.fill(QtGui.QColor("gray"))

        pixmap = pixmap.scaled(250, 250, QtCore.Qt.KeepAspectRatioByExpanding, QtCore.Qt.SmoothTransformation)

        # Mask for circular crop
        mask = QtGui.QBitmap(pixmap.size())
        mask.fill(QtCore.Qt.color0)
        painter = QtGui.QPainter(mask)
        painter.setRenderHint(QtGui.QPainter.Antialiasing)
        painter.setBrush(QtCore.Qt.color1)
        painter.drawEllipse(0, 0, pixmap.width(), pixmap.height())
        painter.end()
        pixmap.setMask(mask)

        # Add border outline
        bordered_pixmap = QtGui.QPixmap(pixmap.size())
        bordered_pixmap.fill(QtCore.Qt.transparent)

        painter = QtGui.QPainter(bordered_pixmap)
        painter.setRenderHint(QtGui.QPainter.Antialiasing)

        # Draw the circular image
        painter.setBrush(QtGui.QBrush(pixmap))
        painter.setPen(QtCore.Qt.NoPen)
        painter.drawEllipse(0, 0, pixmap.width(), pixmap.height())

        # Draw border on top
        pen = QtGui.QPen(QtGui.QColor("black"), 6)  # black outline
        painter.setPen(pen)
        painter.setBrush(QtCore.Qt.NoBrush)
        painter.drawEllipse(3, 3, pixmap.width() - 6, pixmap.height() - 6)
        painter.end()

        logo_label.setPixmap(bordered_pixmap)
        logo_label.setAlignment(QtCore.Qt.AlignCenter)

        telecare_label = QtWidgets.QLabel("TeleCare")
        telecare_label.setFont(QtGui.QFont("Serif", 30, QtGui.QFont.Bold))
        telecare_label.setAlignment(QtCore.Qt.AlignCenter)

        left_panel.addStretch()
        left_panel.addWidget(logo_label)
        left_panel.addWidget(telecare_label)
        left_panel.addStretch()

        # Right panel (login form)
        login_panel = QtWidgets.QFrame()
        login_panel.setStyleSheet("""
            background-color: lightgreen; 
            border: 3px solid black; 
            border-radius: 10px;
        """)
        login_panel.setMinimumWidth(420)

        login_layout = QtWidgets.QVBoxLayout(login_panel)
        login_layout.setContentsMargins(30, 30, 30, 30)
        login_layout.setSpacing(20)

        form_layout = QtWidgets.QFormLayout()

        # Username Field
        username_label = QtWidgets.QLabel("Username:")
        username_label.setFont(QtGui.QFont("Serif", 16, QtGui.QFont.Bold))
        username_label.setStyleSheet("border: none;")

        self.username_field = QtWidgets.QLineEdit()
        self.username_field.setFont(QtGui.QFont("Serif", 16))
        self.username_field.setFixedHeight(45)
        self.username_field.setMinimumWidth(250)

        # Password Field
        password_label = QtWidgets.QLabel("Password:")
        password_label.setFont(QtGui.QFont("Serif", 16, QtGui.QFont.Bold))
        password_label.setStyleSheet("border: none;")

        self.password_field = QtWidgets.QLineEdit()
        self.password_field.setEchoMode(QtWidgets.QLineEdit.Password)
        self.password_field.setFont(QtGui.QFont("Serif", 16))
        self.password_field.setFixedHeight(45)
        self.password_field.setMinimumWidth(250)

        # Login Button
        login_button = QtWidgets.QPushButton("LOGIN")
        login_button.setFont(QtGui.QFont("Serif", 16, QtGui.QFont.Bold))
        login_button.setStyleSheet("""
            QPushButton {
                background-color: slateblue; 
                color: white; 
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: mediumslateblue;
            }
        """)
        login_button.setFixedHeight(45)
        login_button.setMinimumWidth(250)
        # Connect the button to the login logic
        login_button.clicked.connect(self.login_pass)

        # Add fields and button to the form layout
        form_layout.addRow(username_label, self.username_field)
        form_layout.addRow(password_label, self.password_field)
        form_layout.addRow("", login_button)

        # Finalize login panel layout
        login_layout.addStretch(1)
        login_layout.addLayout(form_layout)
        login_layout.addStretch(1)

        # Finalize main layout
        main_layout.addLayout(left_panel, 1)
        main_layout.addWidget(login_panel, 1)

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
