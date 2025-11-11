from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from bson import ObjectId
from datetime import datetime

orders_bp = Blueprint("orders", __name__)

def init_orders(mongo):
    db = mongo.db

    @orders_bp.route("/", methods=["POST"])
    @jwt_required()
    def create_order():
        """Create a new order"""
        data = request.get_json()
        user_id = get_jwt_identity()  # current logged-in user
        products = data.get("products", [])

        if not products:
            return jsonify({"error": "No products in order"}), 400

        # Calculate total
        total_amount = 0
        order_items = []
        for item in products:
            product = db.products.find_one({"_id": ObjectId(item["product_id"])})
            if not product:
                return jsonify({"error": f"Product {item['product_id']} not found"}), 404

            quantity = int(item.get("quantity", 1))
            subtotal = product["price"] * quantity
            total_amount += subtotal

            order_items.append({
                "product_id": str(product["_id"]),
                "name": product["name"],
                "price": product["price"],
                "quantity": quantity
            })

        order = {
            "user_id": user_id,
            "products": order_items,
            "total_amount": total_amount,
            "status": "pending",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }

        result = db.orders.insert_one(order)
        order["_id"] = str(result.inserted_id)

        return jsonify({"message": "Order placed", "order": order}), 201

    @orders_bp.route("/", methods=["GET"])
    @jwt_required()
    def get_orders():
        """Get all orders for logged-in user"""
        user_id = get_jwt_identity()
        orders = []
        for order in db.orders.find({"user_id": user_id}):
            order["_id"] = str(order["_id"])
            orders.append(order)
        return jsonify(orders), 200

    @orders_bp.route("/<id>", methods=["GET"])
    @jwt_required()
    def get_order(id):
        """Get a single order"""
        order = db.orders.find_one({"_id": ObjectId(id)})
        if not order:
            return jsonify({"error": "Order not found"}), 404
        order["_id"] = str(order["_id"])
        return jsonify(order), 200

    @orders_bp.route("/<id>", methods=["PUT"])
    @jwt_required()
    def update_order_status(id):
        """Admin: Update order status"""
        data = request.get_json()
        status = data.get("status")

        if status not in ["pending", "paid", "shipped", "delivered", "cancelled"]:
            return jsonify({"error": "Invalid status"}), 400

        result = db.orders.update_one(
            {"_id": ObjectId(id)},
            {"$set": {"status": status, "updated_at": datetime.utcnow()}}
        )

        if result.matched_count == 0:
            return jsonify({"error": "Order not found"}), 404

        return jsonify({"message": "Order status updated"}), 200

    return orders_bp
