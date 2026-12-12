# RevoShop Backend & Database (`revoshop-db`)

Relational PostgreSQL database schema and modular Flask + SQLAlchemy REST API for the **RevoShop** e-commerce platform.

## Tech Stack
- **Database:** PostgreSQL 19 (`revoshop_db`)
- **Backend:** Python 3, Flask, Flask-SQLAlchemy, Flask-Migrate (`psycopg` v3)
- **Tools:** pgAdmin 4, Postman, Git/GitHub

## Project Structure
```text
revoshop-db/
├── app/
│   ├── __init__.py       # Flask application factory
│   ├── extensions.py     # SQLAlchemy & Flask-Migrate instances
│   ├── models.py         # User, Category, Product, Order, OrderItem models
│   └── routes.py         # REST API endpoints
├── migrations/           # Alembic / Flask-Migrate version history
├── config.py             # Database URI & app configuration
├── run.py                # Local development server entry point
├── requirements.txt      # Python dependencies
├── schema.sql            # Checkpoint 1 PostgreSQL DDL schema
├── seed.sql              # Checkpoint 1 sample data
└── queries.sql           # Checkpoint 1 validation queries
```

## Database Setup (Checkpoint 1)

1. Create a PostgreSQL database named `revoshop_db` in pgAdmin 4 or `psql`:
   ```bash
   createdb revoshop_db
   ```
2. Run the schema, seed data, and validation queries:
   ```bash
   psql -d revoshop_db -f schema.sql
   psql -d revoshop_db -f seed.sql
   psql -d revoshop_db -f queries.sql
   ```

## Local API Setup & Running (Checkpoint 2)

1. **Create and activate a virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure database connection (optional if using default local role):**
   ```bash
   export DATABASE_URL="postgresql+psycopg://<username>:<password>@localhost:5432/revoshop_db"
   ```

4. **Apply database migrations:**
   ```bash
   export FLASK_APP=run.py
   flask db upgrade
   ```

5. **Start the Flask server:**
   ```bash
   python run.py
   ```
   The API runs locally at `http://127.0.0.1:5000`.

## API Endpoints

| Resource | Method | Endpoint | Description |
| :--- | :--- | :--- | :--- |
| **Users** | `POST` | `/users` | Register a new user (`full_name`, `email`, `password`, `shipping_address`, optional `phone_number`, `role`) |
| **Users** | `GET` | `/users` | List all registered users |
| **Users** | `GET` | `/users/<id>` | Retrieve a single user by ID |
| **Categories** | `GET` | `/categories` | List all product categories |
| **Categories** | `POST` | `/categories` | Create a new category |
| **Products** | `GET` | `/products` | List all products (supports `?category_id=<id>`) |
| **Products** | `GET` | `/products/<id>` | Retrieve a single product by ID |
| **Products** | `POST` | `/products` | Create a new product (`category_id`, `name`, `sku`, `price`, `stock_quantity`) |
| **Products** | `PUT` | `/products/<id>` | Update an existing product |
| **Products** | `DELETE` | `/products/<id>` | Delete a product (if unreferenced by orders) |
| **Orders** | `POST` | `/orders` | Place a multi-item order, calculate `total_amount`, and decrement stock |
| **Orders** | `GET` | `/orders` | List all orders with line items (supports `?user_id=<id>`) |
| **Orders** | `GET` | `/orders/<id>` | Retrieve a single order and its items |
| **Orders** | `PATCH` | `/orders/<id>/status` | Update order status (`pending`, `paid`, `shipped`, `delivered`, `cancelled`) |