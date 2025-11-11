
    
from flask import Flask, jsonify, render_template
from flask_pymongo import PyMongo
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from routes.users import init_users
from routes.products import init_products
from routes.orders import init_orders

app = Flask(__name__)
CORS(app)

# MongoDB connection
app.config["MONGO_URI"] = "mongodb+srv://dicey_sinclair:sinclair2003@cluster0.s0gedcx.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
mongo = PyMongo(app)

# JWT config
app.config["JWT_SECRET_KEY"] = "supersecretkey"  # change to strong secret
jwt = JWTManager(app)

# Register routes
users_bp = init_users(mongo)
products_bp = init_products(mongo)
app.register_blueprint(users_bp, url_prefix="/api/users")
app.register_blueprint(products_bp, url_prefix="/api/products")

# inside app.py
orders_bp = init_orders(mongo)
app.register_blueprint(orders_bp, url_prefix="/api/orders")

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api")
def api_home():
    return jsonify({"message": "Welcome to FutureStore API 🚀"})

if __name__ == "__main__":
    app.run(debug=True)

