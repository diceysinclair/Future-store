from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token
from datetime import datetime

users_bp = Blueprint("users", __name__)

def init_users(mongo):
    db = mongo.db

    @users_bp.route("/register", methods=["POST"])
    def register():
        data = request.get_json()
        username = data.get("username")
        email = data.get("email")
        password = data.get("password")

        if not username or not email or not password:
            return jsonify({"error": "All fields are required"}), 400

        if db.users.find_one({"email": email}):
            return jsonify({"error": "Email already exists"}), 400

        hashed_pw = generate_password_hash(password)
        user = {
            "username": username,
            "email": email,
            "password": hashed_pw,
            "role": "customer",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        db.users.insert_one(user)
        return jsonify({"message": "User registered successfully"}), 201

    @users_bp.route("/login", methods=["POST"])
    def login():
        data = request.get_json()
        email = data.get("email")
        password = data.get("password")

        user = db.users.find_one({"email": email})
        if not user or not check_password_hash(user["password"], password):
            return jsonify({"error": "Invalid credentials"}), 401

        token = create_access_token(identity=str(user["_id"]))
        return jsonify({"token": token}), 200

    return users_bp
