from flask import Flask, jsonify, render_template, request
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)

# JWT config
app.config["JWT_SECRET_KEY"] = "supersecretkey"  # change to strong secret
jwt = JWTManager(app)

# Database setup
def init_db():
    conn = sqlite3.connect('futurestore.db')
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'customer',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Products table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            stock INTEGER DEFAULT 0,
            description TEXT,
            category TEXT DEFAULT 'General',
            image_url TEXT
        )
    ''')
    
    # Orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            products TEXT,
            total_amount REAL,
            status TEXT DEFAULT 'paid',
            payment_details TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect('futurestore.db')
    conn.row_factory = sqlite3.Row
    return conn

# Routes
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api")
def api_home():
    return jsonify({"message": "Welcome to FutureStore API 🚀"})

# User routes
@app.route("/api/users/register", methods=["POST"])
def register():
    data = request.get_json()
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if not username or not email or not password:
        return jsonify({"error": "All fields are required"}), 400

    conn = get_db()
    cursor = conn.cursor()
    
    # Check if email exists
    cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
    if cursor.fetchone():
        conn.close()
        return jsonify({"error": "Email already exists"}), 400

    hashed_pw = generate_password_hash(password)
    cursor.execute(
        "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
        (username, email, hashed_pw)
    )
    conn.commit()
    conn.close()
    
    return jsonify({"message": "User registered successfully"}), 201

@app.route("/api/users/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()
    conn.close()

    if not user or not check_password_hash(user['password'], password):
        return jsonify({"error": "Invalid credentials"}), 401

    token = create_access_token(identity=str(user['id']))
    return jsonify({"token": token}), 200

# Product routes
@app.route("/api/products/", methods=["GET"])
def get_products():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products")
    products = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(products), 200

@app.route("/api/products/<int:id>", methods=["GET"])
def get_product(id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products WHERE id = ?", (id,))
    product = cursor.fetchone()
    conn.close()
    
    if not product:
        return jsonify({"error": "Product not found"}), 404
    
    return jsonify(dict(product)), 200

@app.route("/api/products/", methods=["POST"])
@jwt_required()
def add_product():
    data = request.get_json()
    name = data.get("name")
    price = data.get("price")
    stock = data.get("stock", 0)
    description = data.get("description", "")
    category = data.get("category", "General")
    image_url = data.get("image_url", "")

    if not name or not price:
        return jsonify({"error": "Name and price are required"}), 400

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO products (name, price, stock, description, category, image_url) VALUES (?, ?, ?, ?, ?, ?)",
        (name, float(price), int(stock), description, category, image_url)
    )
    product_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return jsonify({
        "message": "Product added", 
        "product": {
            "id": product_id,
            "name": name,
            "price": float(price),
            "stock": int(stock),
            "description": description,
            "category": category,
            "image_url": image_url
        }
    }), 201

# Order routes
@app.route("/api/orders/", methods=["POST"])
@jwt_required()
def create_order():
    data = request.get_json()
    user_id = get_jwt_identity()
    products = data.get("products", [])
    payment_details = data.get("payment_details", {})

    if not products:
        return jsonify({"error": "No products in order"}), 400

    conn = get_db()
    cursor = conn.cursor()
    
    # Calculate total
    total_amount = 0
    order_items = []
    
    for item in products:
        cursor.execute("SELECT * FROM products WHERE id = ?", (item["product_id"],))
        product = cursor.fetchone()
        
        if not product:
            conn.close()
            return jsonify({"error": f"Product {item['product_id']} not found"}), 404

        quantity = int(item.get("quantity", 1))
        
        # Check stock
        if product["stock"] < quantity:
            conn.close()
            return jsonify({"error": f"Insufficient stock for {product['name']}"}), 400

        subtotal = product["price"] * quantity
        total_amount += subtotal

        order_items.append({
            "product_id": product["id"],
            "name": product["name"],
            "price": product["price"],
            "quantity": quantity
        })

        # Update stock
        cursor.execute(
            "UPDATE products SET stock = stock - ? WHERE id = ?",
            (quantity, product["id"])
        )

    # Insert order
    cursor.execute(
        "INSERT INTO orders (user_id, products, total_amount, payment_details, status) VALUES (?, ?, ?, ?, ?)",
        (user_id, json.dumps(order_items), total_amount, json.dumps(payment_details), "paid")
    )
    order_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return jsonify({
        "message": "Order placed successfully", 
        "order": {
            "id": order_id,
            "user_id": user_id,
            "products": order_items,
            "total_amount": total_amount,
            "status": "paid"
        }
    }), 201

@app.route("/api/orders/", methods=["GET"])
@jwt_required()
def get_orders():
    user_id = get_jwt_identity()
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders WHERE user_id = ?", (user_id,))
    orders = []
    
    for row in cursor.fetchall():
        order = dict(row)
        order['products'] = json.loads(order['products'])
        orders.append(order)
    
    conn.close()
    return jsonify(orders), 200

if __name__ == "__main__":
    init_db()
    app.run(debug=True)