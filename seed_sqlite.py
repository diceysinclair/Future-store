import sqlite3

# Sample products with images
sample_products = [
    ("Wireless Bluetooth Headphones", 79.99, 50, "High-quality wireless headphones with noise cancellation", "Electronics", "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&h=300&fit=crop"),
    ("Smart Fitness Watch", 199.99, 30, "Track your fitness goals with this advanced smartwatch", "Electronics", "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400&h=300&fit=crop"),
    ("Organic Coffee Beans", 24.99, 100, "Premium organic coffee beans from sustainable farms", "Food & Beverage", "https://images.unsplash.com/photo-1559056199-641a0ac8b55e?w=400&h=300&fit=crop"),
    ("Ergonomic Office Chair", 299.99, 15, "Comfortable office chair with lumbar support", "Furniture", "https://images.unsplash.com/photo-1586023492125-27b2c045efd7?w=400&h=300&fit=crop"),
    ("Portable Phone Charger", 39.99, 75, "Fast-charging portable battery pack for all devices", "Electronics", "https://images.unsplash.com/photo-1609091839311-d5365f9ff1c5?w=400&h=300&fit=crop"),
    ("Yoga Mat Premium", 49.99, 40, "Non-slip yoga mat perfect for all fitness levels", "Sports & Fitness", "https://images.unsplash.com/photo-1544367567-0f2fcb009e0b?w=400&h=300&fit=crop"),
    ("Wireless Gaming Mouse", 89.99, 25, "High-precision gaming mouse with RGB lighting", "Electronics", "https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=400&h=300&fit=crop"),
    ("Stainless Steel Water Bottle", 19.99, 60, "Insulated water bottle keeps drinks cold for 24 hours", "Sports & Fitness", "https://images.unsplash.com/photo-1602143407151-7111542de6e8?w=400&h=300&fit=crop"),
    ("Laptop Stand Adjustable", 59.99, 35, "Ergonomic aluminum laptop stand for better posture", "Electronics", "https://images.unsplash.com/photo-1527142879-c2d478ffc136?w=400&h=300&fit=crop"),
    ("Organic Green Tea", 18.99, 80, "Premium loose leaf green tea with antioxidants", "Food & Beverage", "https://images.unsplash.com/photo-1556679343-c7306c1976bc?w=400&h=300&fit=crop"),
    ("Bluetooth Speaker", 129.99, 20, "Portable waterproof speaker with amazing sound quality", "Electronics", "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=400&h=300&fit=crop"),
    ("Running Shoes", 149.99, 45, "Lightweight running shoes with superior cushioning", "Sports & Fitness", "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400&h=300&fit=crop")
]

def seed_products():
    conn = sqlite3.connect('futurestore.db')
    cursor = conn.cursor()
    
    # Clear existing products
    cursor.execute("DELETE FROM products")
    
    # Insert sample products
    cursor.executemany(
        "INSERT INTO products (name, price, stock, description, category, image_url) VALUES (?, ?, ?, ?, ?, ?)",
        sample_products
    )
    
    conn.commit()
    
    # Display inserted products
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()
    
    print(f"Inserted {len(products)} products:")
    for product in products:
        print(f"- {product[1]}: ${product[2]}")
    
    conn.close()

if __name__ == "__main__":
    seed_products()