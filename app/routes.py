from decimal import Decimal
from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash
from app.extensions import db
from app.models import Category, Order, OrderItem, Product, User

main_bp = Blueprint("main", __name__)

VALID_ORDER_STATUSES = {"pending", "paid", "shipped", "delivered", "cancelled"}


# --- User Routes ---
@main_bp.post("/users")
def create_user():
    data = request.get_json(silent=True) or {}
    full_name = (data.get("full_name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    phone_number = (data.get("phone_number") or "").strip() or None
    shipping_address = (data.get("shipping_address") or "").strip()
    role = (data.get("role") or "customer").strip().lower()

    if not full_name or not email or not password or not shipping_address:
        return (
            jsonify(
                {
                    "error": "full_name, email, password, and shipping_address are required"
                }
            ),
            400,
        )

    if role not in {"customer", "admin"}:
        return jsonify({"error": "role must be 'customer' or 'admin'"}), 400

    new_user = User(
        full_name=full_name,
        email=email,
        password_hash=generate_password_hash(password),
        phone_number=phone_number,
        shipping_address=shipping_address,
        role=role,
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


# --- Category Routes ---
@main_bp.get("/categories")
def get_categories():
    categories = Category.query.order_by(Category.id.asc()).all()
    return jsonify([c.to_dict() for c in categories]), 200


@main_bp.post("/categories")
def create_category():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    description = (data.get("description") or "").strip() or None

    if not name:
        return jsonify({"error": "name is required"}), 400

    category = Category(name=name, description=description)
    try:
        db.session.add(category)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Category name already exists"}), 409

    return jsonify(category.to_dict()), 201


# --- Product CRUD Routes (PostgreSQL) ---
@main_bp.get("/products")
def get_products():
    category_id = request.args.get("category_id", type=int)
    query = Product.query
    if category_id is not None:
        query = query.filter_by(category_id=category_id)
    products = query.order_by(Product.id.asc()).all()
    return jsonify([p.to_dict() for p in products]), 200


@main_bp.get("/products/<int:product_id>")
def get_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(product.to_dict()), 200


@main_bp.post("/products")
def create_product():
    data = request.get_json(silent=True) or {}
    category_id = data.get("category_id")
    name = (data.get("name") or "").strip()
    sku = (data.get("sku") or "").strip()
    description = (data.get("description") or "").strip() or None
    price = data.get("price")
    stock_quantity = data.get("stock_quantity", 0)

    if category_id is None or not name or not sku or price is None:
        return (
            jsonify({"error": "category_id, name, sku, and price are required"}),
            400,
        )

    if Decimal(str(price)) < 0 or int(stock_quantity) < 0:
        return jsonify({"error": "price and stock_quantity must be >= 0"}), 400

    if db.session.get(Category, category_id) is None:
        return jsonify({"error": "Category not found"}), 404

    product = Product(
        category_id=category_id,
        name=name,
        sku=sku,
        description=description,
        price=Decimal(str(price)),
        stock_quantity=int(stock_quantity),
    )

    try:
        db.session.add(product)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "SKU already exists"}), 409

    return jsonify(product.to_dict()), 201


@main_bp.put("/products/<int:product_id>")
def update_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "Product not found"}), 404

    data = request.get_json(silent=True) or {}

    if "category_id" in data:
        if db.session.get(Category, data["category_id"]) is None:
            return jsonify({"error": "Category not found"}), 404
        product.category_id = data["category_id"]
    if "name" in data:
        product.name = data["name"].strip()
    if "sku" in data:
        product.sku = data["sku"].strip()
    if "description" in data:
        product.description = data["description"]
    if "price" in data:
        if Decimal(str(data["price"])) < 0:
            return jsonify({"error": "price must be >= 0"}), 400
        product.price = Decimal(str(data["price"]))
    if "stock_quantity" in data:
        if int(data["stock_quantity"]) < 0:
            return jsonify({"error": "stock_quantity must be >= 0"}), 400
        product.stock_quantity = int(data["stock_quantity"])

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "SKU already exists"}), 409

    return jsonify(product.to_dict()), 200


@main_bp.delete("/products/<int:product_id>")
def delete_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "Product not found"}), 404

    try:
        db.session.delete(product)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return (
            jsonify(
                {"error": "Cannot delete product referenced by existing orders"}
            ),
            409,
        )

    return jsonify({"message": f"Product {product_id} deleted"}), 200


# --- Order & OrderItem Routes ---
@main_bp.post("/orders")
def create_order():
    data = request.get_json(silent=True) or {}
    user_id = data.get("user_id")
    items_data = data.get("items") or []

    if user_id is None or not isinstance(items_data, list) or len(items_data) == 0:
        return (
            jsonify({"error": "user_id and a non-empty items list are required"}),
            400,
        )

    user = db.session.get(User, user_id)
    if user is None:
        return jsonify({"error": "User not found"}), 404

    total_amount = Decimal("0.00")
    order = Order(user_id=user_id, status="pending", total_amount=Decimal("0.00"))
    db.session.add(order)

    seen_products = set()
    for entry in items_data:
        product_id = entry.get("product_id")
        quantity = entry.get("quantity")

        if product_id is None or quantity is None or int(quantity) <= 0:
            db.session.rollback()
            return (
                jsonify({"error": "Each item needs product_id and quantity > 0"}),
                400,
            )

        if product_id in seen_products:
            db.session.rollback()
            return (
                jsonify({"error": f"Duplicate product_id {product_id} in order"}),
                400,
            )
        seen_products.add(product_id)

        product = db.session.get(Product, product_id)
        if product is None:
            db.session.rollback()
            return jsonify({"error": f"Product {product_id} not found"}), 404

        qty = int(quantity)
        if product.stock_quantity < qty:
            db.session.rollback()
            return (
                jsonify(
                    {
                        "error": f"Insufficient stock for '{product.name}' (available: {product.stock_quantity})"
                    }
                ),
                400,
            )

        product.stock_quantity -= qty
        line_total = product.price * qty
        total_amount += line_total

        order.items.append(
            OrderItem(
                product_id=product.id,
                quantity=qty,
                unit_price=product.price,
            )
        )

    order.total_amount = total_amount
    db.session.commit()
    return jsonify(order.to_dict()), 201


@main_bp.get("/orders")
def get_orders():
    user_id = request.args.get("user_id", type=int)
    query = Order.query
    if user_id is not None:
        query = query.filter_by(user_id=user_id)
    orders = query.order_by(Order.id.asc()).all()
    return jsonify([o.to_dict() for o in orders]), 200


@main_bp.get("/orders/<int:order_id>")
def get_order(order_id):
    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify({"error": "Order not found"}), 404
    return jsonify(order.to_dict()), 200


@main_bp.patch("/orders/<int:order_id>/status")
def update_order_status(order_id):
    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify({"error": "Order not found"}), 404

    data = request.get_json(silent=True) or {}
    status = (data.get("status") or "").strip().lower()
    if status not in VALID_ORDER_STATUSES:
        return (
            jsonify(
                {
                    "error": f"status must be one of: {', '.join(sorted(VALID_ORDER_STATUSES))}"
                }
            ),
            400,
        )

    order.status = status
    db.session.commit()
    return jsonify(order.to_dict()), 200