# Initial data
# Soon to put a database here and use as function for inventory

inventory_data = {
    "Antibiotics": [{"name": "Amoxicillin", "stock": 89, "expiry": "2025-12-30"}],
    "Painkiller": [{"name": "Paracetamol", "stock": 25, "expiry": "2024-11-01"}],
    "Vitamins": [{"name": "Vitamin D tabs", "stock": 17, "expiry": "2023-09-15"}],
}

# ---- Category operations ----
def get_all_categories():
    return inventory_data.keys()

def add_category(name):
    if name not in inventory_data:
        inventory_data[name] = []

def rename_category(old_name, new_name):
    if old_name in inventory_data and new_name not in inventory_data:
        inventory_data[new_name] = inventory_data.pop(old_name)

def delete_category(name):
    if name in inventory_data:
        inventory_data.pop(name)

# ---- Medicine operations ----
def get_medicines(category):
    return inventory_data.get(category, [])

def add_medicine(category, medicine):
    if category in inventory_data:
        inventory_data[category].append(medicine)

def update_medicine(category, index, medicine):
    if category in inventory_data and 0 <= index < len(inventory_data[category]):
        inventory_data[category][index] = medicine

def delete_medicine(category, index):
    if category in inventory_data and 0 <= index < len(inventory_data[category]):
        inventory_data[category].pop(index)
