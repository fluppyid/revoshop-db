from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash
from app.extensions import db
from app.models import User

main_bp = Blueprint("main", __name__)

PRODUCTS = [
    {"id": 1, "name": "Wireless Noise-Cancelling Headphones", "price": 149.99},
    {"id": 2, "name": "75% Mechanical Keyboard (Tactile)", "price": 119.50},
    {"id": 3, "name": "Heavyweight Boxy Hoodie - Charcoal", "price": 68.00},
]


# --- Warm-Up Product Routes (migrated to DB in Phase 3) ---
@main_bp.get("/products")
def get_products():
    return jsonify(PRODUCTS), 200


@main_bp.get("/products/<int:product_id>")
def get_product(product_id):
    product = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if product is None:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(product), 200


# --- User Routes (PostgreSQL via SQLAlchemy) ---
@main_bp.post("/users")
def create_user():
    data = request.get_json(silent=True) or {}
    full_name = (data.get("full_name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    phone_number = (data.get("phone_number") or "").strip() or None
    shipping_address = (data.get("shipping_address") or "").strip()

    if not full_name or not email or not password or not shipping_address:
        return (
            jsonify(
                {
                    "error": "full_name, email, password, and shipping_address are required"
                }
            ),
            400,
        )

    new_user = User(
        full_name=full_name,
        email=email,
        password_hash=generate_password_hash(password),
        phone_number=phone_number,
        shipping_address=shipping_address,
    )

    try:
        db.session.add(new_user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Email is already registered"}), 409

    return jsonify(new_user.to_dict()), 201


@main_bp.get("/users")
def get_users():
    users = User.query.order_by(User.id.asc()).all()
    return jsonify([u.to_dict() for u in users]), 200


@main_bp.get("/users/<int:user_id>")
def get_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user.to_dict()), 200