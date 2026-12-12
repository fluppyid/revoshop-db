from flask import Blueprint, jsonify

main_bp = Blueprint("main", __name__)

PRODUCTS = [
    {"id": 1, "name": "Wireless Noise-Cancelling Headphones", "price": 149.99},
    {"id": 2, "name": "75% Mechanical Keyboard (Tactile)", "price": 119.50},
    {"id": 3, "name": "Heavyweight Boxy Hoodie - Charcoal", "price": 68.00},
]

@main_bp.get("/products")
def get_products():
    return jsonify(PRODUCTS), 200

@main_bp.get("/products/<int:product_id>")
def get_product(product_id):
    product = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if product is None:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(product), 200
