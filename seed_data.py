from pymongo import MongoClient
from datetime import datetime

# MongoDB connection
client = MongoClient("mongodb+srv://dicey_sinclair:sinclair2003@cluster0.s0gedcx.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")
db = client.futurestore

# Sample products
sample_products = [
    {
        "name": "Wireless Bluetooth Headphones",
        "price": 79.99,
        "stock": 50,
        "description": "High-quality wireless headphones with noise cancellation",
        "category": "Electronics"
    },
    {
        "name": "Smart Fitness Watch",
        "price": 199.99,
        "stock": 30,
        "description": "Track your fitness goals with this advanced smartwatch",
        "category": "Electronics"
    },
    {
        "name": "Organic Coffee Beans",
        "price": 24.99,
        "stock": 100,
        "description": "Premium organic coffee beans from sustainable farms",
        "category": "Food & Beverage"
    },
    {
        "name": "Ergonomic Office Chair",
        "price": 299.99,
        "stock": 15,
        "description": "Comfortable office chair with lumbar support",
        "category": "Furniture"
    },
    {
        "name": "Portable Phone Charger",
        "price": 39.99,
        "stock": 75,
        "description": "Fast-charging portable battery pack for all devices",
        "category": "Electronics"
    },
    {
        "name": "Yoga Mat Premium",
        "price": 49.99,
        "stock": 40,
        "description": "Non-slip yoga mat perfect for all fitness levels",
        "category": "Sports & Fitness"
    }
]

def seed_products():
    # Clear existing products
    db.products.delete_many({})
    
    # Insert sample products
    result = db.products.insert_many(sample_products)
    print(f"Inserted {len(result.inserted_ids)} products")
    
    # Display inserted products
    for product in db.products.find():
        print(f"- {product['name']}: ${product['price']}")

if __name__ == "__main__":
    seed_products()