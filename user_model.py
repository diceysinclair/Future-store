
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime

client = MongoClient('mongodb+srv://dicey_sinclair:sinclair2003@cluster0.s0gedcx.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0')  # Update with your MongoDB URI if needed
db = client['future_store']  # Use your database name
users_collection = db['users']


def add_user(
    username,
    email,
    password,
    role="customer",
    first_name=None,
    last_name=None,
    phone=None,
    address=None,  # dict: {street, city, state, zip}
    profile_image_url=None,
    is_active=True,
    last_login=None,
    date_of_birth=None
):
    user = {
        "username": username,
        "email": email,
        "password": password,  # Store hashed password
        "role": role,
        "first_name": first_name,
        "last_name": last_name,
        "phone": phone,
        "address": address,
        "profile_image_url": profile_image_url,
        "is_active": is_active,
        "last_login": last_login,
        "date_of_birth": date_of_birth,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    # Remove keys with None values
    user = {k: v for k, v in user.items() if v is not None}
    result = users_collection.insert_one(user)
    return str(result.inserted_id)
