from PyQt5 import QtWidgets, QtCore, QtGui
import file_handler  # <--- NEW IMPORT


# --- Remove Embedded Sample Data ---
# No need for hardcoded data anymore, as it comes from file_handler
# STAFF_RECORDS is removed.


class AdminStaffControl(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        # Load all user data, filter for staff (non-admin)
        all_users = file_handler.load_users()
        # staff_data will hold all users, including admin, for easy management/saving
        self.staff_data = all_users
        self.editing_index = None
        self._editing_old_password = ""

        # ... (rest of the __init__ remains the same) ...
        # ... (removed boilerplate for brevity) ...

        # Load initial data
        self._load_table()

    # ... (other methods like _update_button_states remain the same) ...

    def _get_staff_records_only(self):
        """Returns only non-admin users for display in the table."""
        # The admin can only manage staff, so we filter the list here
        return [record for record in self.staff_data if record.get("role") != "admin"]

    def _load_table(self):
        """Populates the table with staff data (non-admin)."""
        staff_list_for_display = self._get_staff_records_only()

        self.table.setRowCount(0)
        for i, record in enumerate(staff_list_for_display):
            self.table.insertRow(i)
            # Username
            self.table.setItem(i, 0, QtWidgets.QTableWidgetItem(record["username"]))
            # Password (Displaying a fake "hash" for security reasons in UI)
            # NOTE: The editing index now points to the index in the *filtered* list.
            hash_display = "**********"
            if self.editing_index is not None and self.staff_data[self.editing_index]["username"] == record["username"]:
                hash_display = record["password"]

            self.table.setItem(i, 1, QtWidgets.QTableWidgetItem(hash_display))
            # Gender
            self.table.setItem(i, 2, QtWidgets.QTableWidgetItem(record["gender"]))

    # --- CRUD Operations ---

    # ... (_validate_input remains the same) ...

    def _add_staff(self):
        """Adds a new staff member and saves to file."""
        try:
            validation_result = self._validate_input()
            if validation_result is False:
                return

            name, password = validation_result
            gender = self.gender_input.currentText()

            # Check for unique username across ALL users (staff and admin)
            if any(record["username"].lower() == name.lower() for record in self.staff_data):
                raise ValueError("Username already exists. Please choose a unique name.")

            new_record = {
                "username": name,
                "password": password,
                "role": "staff",  # <--- FORCE ROLE AS STAFF
                "gender": gender
            }
            self.staff_data.append(new_record)

            file_handler.save_users(self.staff_data)  # <--- SAVE TO FILE
            self._load_table()

            # Clear fields after successful addition
            self.name_input.clear()
            self.password_input.clear()
            self.gender_input.setCurrentIndex(0)

            QtWidgets.QMessageBox.information(self, "Success", f"Staff '{name}' added successfully!")

        except ValueError as ve:
            QtWidgets.QMessageBox.warning(self, "Input Error", str(ve))
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error", f"An unexpected error occurred: {e}")

    def _enter_edit_mode(self):
        """Loads selected row data into the form for editing."""
        selected_items = self.table.selectedItems()
        if not selected_items:
            QtWidgets.QMessageBox.warning(self, "Selection Error", "Please select a staff member to edit.")
            return

        selected_table_row = selected_items[0].row()

        # Get the actual user record based on the table's *filtered* list
        staff_to_edit = self._get_staff_records_only()[selected_table_row]

        # Find the index of this user in the *unfiltered* self.staff_data list
        # This is the index we use to perform the update
        original_index_in_all_data = next(
            (i for i, record in enumerate(self.staff_data) if record["username"] == staff_to_edit["username"]),
            None
        )

        if original_index_in_all_data is None:
            QtWidgets.QMessageBox.critical(self, "Error", "Could not find staff record for editing.")
            return

        self.editing_index = original_index_in_all_data  # Store the index in the master list

        record = self.staff_data[self.editing_index]

        self.name_input.setText(record["username"])
        self.password_input.setText(record["password"])
        self._editing_old_password = record["password"]

        gender_index = self.gender_input.findText(record["gender"])
        self.gender_input.setCurrentIndex(gender_index)

        # ... (rest of the UI changes remain the same) ...

        self.add_btn.setVisible(False)
        self.edit_btn.setVisible(False)
        self.delete_btn.setVisible(False)
        self.save_btn.setVisible(True)
        self.cancel_btn.setVisible(True)

        self.name_input.setReadOnly(True)
        self.name_input.setStyleSheet("background-color: #f0f0f0;")

        self.table.clearSelection()
        self._update_button_states()

    def _save_edit(self):
        """Saves changes made in the form back to the data and file."""
        if self.editing_index is None:
            return

        try:
            validation_result = self._validate_input()
            if validation_result is False:
                return

            name, password = validation_result
            gender = self.gender_input.currentText()

            # Preserve the original role
            original_role = self.staff_data[self.editing_index]["role"]
            original_name = self.staff_data[self.editing_index]["username"]

            # Update the record in the master list
            self.staff_data[self.editing_index] = {
                "username": original_name,
                "password": password,
                "role": original_role,
                "gender": gender
            }

            file_handler.save_users(self.staff_data)  # <--- SAVE TO FILE

            # Exit edit mode
            self._cancel_edit()
            self._load_table()

            QtWidgets.QMessageBox.information(self, "Success", f"Staff '{original_name}' updated successfully!")

        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Error", f"An unexpected error occurred: {e}")

    # ... (_cancel_edit remains the same) ...

    def _delete_staff(self):
        """Deletes the selected staff member and saves to file."""
        selected_items = self.table.selectedItems()
        if not selected_items:
            QtWidgets.QMessageBox.warning(self, "Selection Error", "Please select a staff member to delete.")
            return

        selected_table_row = selected_items[0].row()
        staff_to_delete = self._get_staff_records_only()[selected_table_row]
        staff_name = staff_to_delete["username"]

        # Find the index in the *unfiltered* self.staff_data list
        original_index = next(
            (i for i, record in enumerate(self.staff_data) if record["username"] == staff_name),
            None
        )

        if original_index is None:
            QtWidgets.QMessageBox.critical(self, "Error", "Could not find staff record for deletion.")
            return

        reply = QtWidgets.QMessageBox.question(
            self, 'Confirm Delete',
            f"Are you sure you want to delete the staff member '{staff_name}'?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.No
        )

        if reply == QtWidgets.QMessageBox.Yes:
            # Remove from data
            self.staff_data.pop(original_index)

            file_handler.save_users(self.staff_data)  # <--- SAVE TO FILE
            self._load_table()
            self._update_button_states()

            # Ensure we exit edit mode if we deleted the row being edited
            if self.editing_index is not None:
                self._cancel_edit()

            QtWidgets.QMessageBox.information(self, "Success", f"Staff '{staff_name}' Deleted Successfully!")