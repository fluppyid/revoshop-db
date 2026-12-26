import uuid
import pytest
from app import create_app
from app.extensions import db
from app.models import Category, Product


@pytest.fixture
def app():
    flask_app = create_app()
    flask_app.config.update(TESTING=True)
    yield flask_app


@pytest.fixture
def db_session(app):
    """Wrap each test in a transaction and roll it back so revoshop_db stays clean."""
    with app.app_context():
        connection = db.engine.connect()
        transaction = connection.begin()

        db.session.bind = connection
        yield db.session

        db.session.remove()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(app, db_session):
    return app.test_client()


def unique_name(prefix="Cat"):
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


# --- GET /categories ---
def test_get_categories_happy(client, db_session):
    name = unique_name("Electronics")
    db_session.add(Category(name=name, description="Gadgets"))
    db_session.flush()

    res = client.get("/categories")
    assert res.status_code == 200
    data = res.get_json()
    assert isinstance(data, list)
    assert any(c["name"] == name for c in data)


def test_get_categories_empty_filter_or_missing_route(client):
    res = client.get("/categories/nonexistent")
    assert res.status_code == 404


# --- GET /categories/<id> ---
def test_get_category_by_id_happy(client, db_session):
    cat = Category(name=unique_name("Audio"), description="Headphones & speakers")
    db_session.add(cat)
    db_session.flush()

    prod = Product(
        category_id=cat.id,
        name="Studio Mic",
        sku=unique_name("SKU"),
        price=150.00,
        stock_quantity=10,
    )
    db_session.add(prod)
    db_session.flush()

    res = client.get(f"/categories/{cat.id}")
    assert res.status_code == 200
    data = res.get_json()
    assert data["id"] == cat.id
    assert data["name"] == cat.name
    assert "products" in data
    assert len(data["products"]) == 1
    assert data["products"][0]["name"] == "Studio Mic"


def test_get_category_by_id_not_found(client):
    res = client.get("/categories/999999")
    assert res.status_code == 404
    assert "error" in res.get_json()


# --- POST /categories ---
def test_create_category_happy(client):
    name = unique_name("Gaming")
    res = client.post(
        "/categories",
        json={"name": name, "description": "Gaming gear"},
    )
    assert res.status_code == 201
    data = res.get_json()
    assert data["name"] == name
    assert data["description"] == "Gaming gear"
    assert "id" in data


def test_create_category_missing_name(client):
    res = client.post("/categories", json={"description": "No name provided"})
    assert res.status_code == 400
    assert res.get_json()["error"] == "name is required"


def test_create_category_blank_name(client):
    res = client.post("/categories", json={"name": "   "})
    assert res.status_code == 400
    assert res.get_json()["error"] == "name is required"


def test_create_category_duplicate_name(client):
    name = unique_name("Dup")
    first = client.post("/categories", json={"name": name})
    assert first.status_code == 201

    second = client.post("/categories", json={"name": name})
    assert second.status_code == 409
    assert "already exists" in second.get_json()["error"]


# --- PUT /categories/<id> ---
def test_update_category_happy(client, db_session):
    cat = Category(name=unique_name("Old"), description="Old desc")
    db_session.add(cat)
    db_session.flush()

    new_name = unique_name("New")
    res = client.put(
        f"/categories/{cat.id}",
        json={"name": new_name, "description": "Updated desc"},
    )
    assert res.status_code == 200
    data = res.get_json()
    assert data["name"] == new_name
    assert data["description"] == "Updated desc"


def test_update_category_not_found(client):
    res = client.put("/categories/999999", json={"name": "Ghost"})
    assert res.status_code == 404
    assert "error" in res.get_json()


def test_update_category_empty_name(client, db_session):
    cat = Category(name=unique_name("Valid"))
    db_session.add(cat)
    db_session.flush()

    res = client.put(f"/categories/{cat.id}", json={"name": "   "})
    assert res.status_code == 400
    assert res.get_json()["error"] == "name cannot be empty"


def test_update_category_duplicate_name(client, db_session):
    name_a = unique_name("CatA")
    cat_a = Category(name=name_a)
    cat_b = Category(name=unique_name("CatB"))
    db_session.add_all([cat_a, cat_b])
    db_session.flush()

    res = client.put(f"/categories/{cat_b.id}", json={"name": name_a})
    assert res.status_code == 409
    assert "already exists" in res.get_json()["error"]


# --- DELETE /categories/<id> ---
def test_delete_category_happy(client, db_session):
    cat = Category(name=unique_name("Temp"))
    db_session.add(cat)
    db_session.flush()

    res = client.delete(f"/categories/{cat.id}")
    assert res.status_code == 200
    assert "deleted" in res.get_json()["message"]

    follow_up = client.get(f"/categories/{cat.id}")
    assert follow_up.status_code == 404


def test_delete_category_not_found(client):
    res = client.delete("/categories/999999")
    assert res.status_code == 404
    assert "error" in res.get_json()


def test_delete_category_with_products_blocked(client, db_session):
    cat = Category(name=unique_name("Protected"))
    db_session.add(cat)
    db_session.flush()

    prod = Product(
        category_id=cat.id,
        name="Linked Item",
        sku=unique_name("SKU"),
        price=25.00,
        stock_quantity=5,
    )
    db_session.add(prod)
    db_session.flush()

    res = client.delete(f"/categories/{cat.id}")
    assert res.status_code == 409
    assert "existing products" in res.get_json()["error"]