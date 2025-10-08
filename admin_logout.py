from PyQt5 import QtWidgets

class LogoutHandler:
    @staticmethod
    def confirm_logout(parent=None) -> bool:
        """
        Show a Yes/No confirmation dialog. Return True if user chose Yes.
        This function does NOT quit the QApplication directly; the caller
        should decide what to do (reopen login, close window, quit app).
        """
        reply = QtWidgets.QMessageBox.question(
            parent,
            "Confirm Logout",
            "Are you sure you want to log out?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.No
        )
        return reply == QtWidgets.QMessageBox.Yes
