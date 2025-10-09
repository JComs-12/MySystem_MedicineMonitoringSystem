from datetime import datetime

patients = [
    {
        "name": "John Doe", "age": 30, "sex": "Male", "address": "123 St", "contact": "123-456-7890",
        "symptoms": "Headache and fever", "diagnosis": "", "medicine": "", "dosage": "", "status": "Active",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    },
    {
        "name": "Jane Smith", "age": 25, "sex": "Female", "address": "456 Ave", "contact": "987-654-3210",
        "symptoms": "Stomachache", "diagnosis": "", "medicine": "", "dosage": "", "status": "Active",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    },
]