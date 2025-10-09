# admin_staffcontrolDATA.py

# in-memory list that holds staff records
# each record: { 'name': str, 'gender': str, 'password': str }
# soon to be replaced by database

staff_records = []




def add_staff(record):
    staff_records.append(record)


def update_staff(index, record):
    if 0 <= index < len(staff_records):
        staff_records[index] = record


def delete_staff(index):
    if 0 <= index < len(staff_records):
        staff_records.pop(index)


def get_all_staff():
    return staff_records