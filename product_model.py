from pymongo import MongoClient
from datetime import datetime

client = MongoClient("mongodb+srv://dicey_sinclair:sinclair2003@cluster0.s0gedcx.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")  # Update with your MongoDB URI if needed

db = client['future_store']  # Use your database name
products_collection = db['products']
collections_collection = db['collections']
def add_collection(
	name,
	description=None,
	image_url=None,
	is_active=True,
	products=None,  # list of product IDs
	created_by=None
):
	collection = {
		"name": name,
		"description": description,
		"image_url": image_url,
		"is_active": is_active,
		"products": products or [],
		"created_by": created_by,
		"created_at": datetime.utcnow(),
		"updated_at": datetime.utcnow()
	}
	# Remove keys with None values
	collection = {k: v for k, v in collection.items() if v is not None}
	result = collections_collection.insert_one(collection)
	return str(result.inserted_id)

def add_product(
	name,
	description=None,
	price=0.0,
	category=None,
	stock=0,
	image_url=None,
	sku=None,
	is_active=True,
	tags=None,
	brand=None,
	weight=None,
	dimensions=None,  # dict: {length, width, height}
	added_by=None
):
	product = {
		"name": name,
		"description": description,
		"price": price,
		"category": category,
		"stock": stock,
		"image_url": image_url,
		"sku": sku,
		"is_active": is_active,
		"tags": tags,
		"brand": brand,
		"weight": weight,
		"dimensions": dimensions,
		"added_by": added_by,
		"created_at": datetime.utcnow(),
		"updated_at": datetime.utcnow()
	}
	# Remove keys with None values
	product = {k: v for k, v in product.items() if v is not None}
	result = products_collection.insert_one(product)
	return str(result.inserted_id)
