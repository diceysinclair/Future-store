from flask import Blueprint, request, jsonify
from bson import ObjectId
from flask_jwt_extended import jwt_required

products_bp = Blueprint("products", __name__)

def init_products(mongo):
    db = mongo.db

    @products_bp.route("/", methods=["GET"])
    def get_products():
        """Fetch all products"""
        products = []
        for product in db.products.find():
            product["_id"] = str(product["_id"])
            products.append(product)
        return jsonify(products), 200

    @products_bp.route("/<id>", methods=["GET"])
    def get_product(id):
        """Fetch a single product by ID"""
        product = db.products.find_one({"_id": ObjectId(id)})
        if not product:
            return jsonify({"error": "Product not found"}), 404

        product["_id"] = str(product["_id"])
        return jsonify(product), 200

    @products_bp.route("/", methods=["POST"])
    @jwt_required()
    def add_product():
        """Add a new product (admin only later)"""
        data = request.get_json()
        name = data.get("name")
        price = data.get("price")
        stock = data.get("stock", 0)
        description = data.get("description", "")
        category = data.get("category", "General")

        if not name or not price:
            return jsonify({"error": "Name and price are required"}), 400

        new_product = {
            "name": name,
            "price": float(price),
            "stock": int(stock),
            "description": description,
            "category": category
        }
        result = db.products.insert_one(new_product)
        new_product["_id"] = str(result.inserted_id)

        return jsonify({"message": "Product added", "product": new_product}), 201

    @products_bp.route("/<id>", methods=["PUT"])
    @jwt_required()
    def update_product(id):
        """Update product details"""
        data = request.get_json()
        updated_fields = {}

        if "name" in data:
            updated_fields["name"] = data["name"]
        if "price" in data:
            updated_fields["price"] = float(data["price"])
        if "stock" in data:
            updated_fields["stock"] = int(data["stock"])
        if "description" in data:
            updated_fields["description"] = data["description"]
        if "category" in data:
            updated_fields["category"] = data["category"]

        result = db.products.update_one({"_id": ObjectId(id)}, {"$set": updated_fields})

        if result.matched_count == 0:
            return jsonify({"error": "Product not found"}), 404

        return jsonify({"message": "Product updated"}), 200

    @products_bp.route("/<id>", methods=["DELETE"])
    @jwt_required()
    def delete_product(id):
        """Delete a product"""
        result = db.products.delete_one({"_id": ObjectId(id)})

        if result.deleted_count == 0:
            return jsonify({"error": "Product not found"}), 404

        return jsonify({"message": "Product deleted"}), 200

    return products_bp
