# RevoShop Backend & Database (`revoshop-db`)

Relational PostgreSQL database schema and modular Flask + SQLAlchemy REST API for the **RevoShop** e-commerce platform.

## Tech Stack
- **Database:** PostgreSQL (`revoshop_db`)
- **Backend:** Python 3, Flask, Flask-SQLAlchemy, Flask-Migrate (`psycopg` v3), `python-dotenv`
- **Testing & Load Simulation:** `pytest`, `Locust`
- **Tools:** pgAdmin 4, Postman, Git/GitHub

## Project Structure
```text
revoshop-db/
├── app/
│   ├── __init__.py           # Flask application factory
│   ├── extensions.py         # SQLAlchemy & Flask-Migrate instances
│   ├── models.py             # User, Category, Product, Order, OrderItem models
│   └── routes.py             # REST API endpoints
├── migrations/               # Alembic / Flask-Migrate version history
├── screenshots/CP3/          # Verification screenshots (pytest, Locust, ERD, Postman)
├── tests/
│   └── test_categories.py    # Category CRUD pytest suite (transaction-rollback fixtures)
├── .env.example              # Environment variable template (no real secrets)
├── config.py                 # Database URI & app configuration
├── locustfile.py             # Locust load simulation script (50 → 200 users)
├── run.py                    # Local development server entry point
├── requirements.txt          # Python dependencies
├── schema.sql                # Checkpoint 1 PostgreSQL DDL schema
├── seed.sql                  # Checkpoint 1 sample data
└── queries.sql               # Checkpoint 1 validation queries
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

## Local API Setup & Running (Checkpoint 2 & 3)

1. **Create and activate a virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   Copy the template file and fill in your local PostgreSQL connection string and secret key:
   ```bash
   cp .env.example .env
   ```
   Never commit `.env` to GitHub.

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
| **Auth** | `POST` | `/auth/login` | Authenticate user with `email` and `password` |
| **Users** | `POST` | `/users` | Register a new user (`full_name`, `email`, `password`, `shipping_address`, optional `phone_number`, `role`) |
| **Users** | `GET` | `/users` | List all registered users |
| **Users** | `GET` | `/users/<id>` | Retrieve a single user by ID |
| **Categories** | `GET` | `/categories` | List all product categories |
| **Categories** | `GET` | `/categories/<id>` | Retrieve a single category by ID |
| **Categories** | `POST` | `/categories` | Create a new category |
| **Categories** | `PUT` | `/categories/<id>` | Update an existing category |
| **Categories** | `DELETE` | `/categories/<id>` | Delete a category (blocked if referenced by products) |
| **Products** | `GET` | `/products` | List all products (supports `?category_id=<id>`) |
| **Products** | `GET` | `/products/<id>` | Retrieve a single product by ID |
| **Products** | `POST` | `/products` | Create a new product (`category_id`, `name`, `sku`, `price`, `stock_quantity`) |
| **Products** | `PUT` | `/products/<id>` | Update an existing product |
| **Products** | `DELETE` | `/products/<id>` | Delete a product (blocked if active orders exist) |
| **Orders** | `POST` | `/orders` | Place a multi-item order, calculate `total_amount`, and decrement stock |
| **Orders** | `GET` | `/orders` | List all orders with line items (supports `?user_id=<id>`) |
| **Orders** | `GET` | `/orders/<id>` | Retrieve a single order and its items |
| **Orders** | `PUT` | `/orders/<id>` | Update an existing order (e.g., `status`) |
| **Orders** | `PATCH` | `/orders/<id>/status` | Update order status (`pending`, `paid`, `shipped`, `delivered`, `cancelled`) |
| **Orders** | `DELETE` | `/orders/<id>` | Delete an order and restore product stock |

## Automated Testing (`pytest`)

Unit and integration tests for all 5 Category CRUD endpoints live in `tests/test_categories.py` and use transaction-rollback fixtures so test runs leave `revoshop_db` unchanged.

```bash
python -m pytest -v
```

**Result:** `15 passed in 0.60s` (covering happy paths and validation/error cases across all Category endpoints).

![Pytest Output](screenshots/CP3/pytest-passed.png)

## Load Testing (`Locust`)

A local load simulation (`locustfile.py`) ramped concurrency from **50 -> 100 -> 150 -> 200 users** against the live Flask API (`GET /products`, `GET /categories`, and `GET /orders`).

```bash
locust -f locustfile.py --host=http://127.0.0.1:5000
```

### Results at 200 Concurrent Users

| Method & Endpoint | Requests | Failures | Median (ms) | 95%ile (ms) | Average (ms) | Max (ms) | Current RPS |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `GET /categories` | 35,031 | 0 | 3 | 9 | 4.21 | 175 | 63.7 |
| `GET /orders` | 17,261 | 0 | 9 | 18 | 10.00 | 204 | 35.8 |
| `GET /products` | 52,004 | 0 | 3 | 9 | 4.31 | 187 | 98.8 |
| **Aggregated** | **104,296** | **0 (0%)** | **4** | **12** | **5.22** | **204** | **198.3** |

*(An initial failure blip on the far left of the chart occurred before the Flask server was started; all requests after startup completed with 0% failures.)*

![Locust Statistics at 200 Users](screenshots/CP3/Statistics_50_to_200.png)
![Locust Charts 50 to 200 Users](screenshots/CP3/Charts_50_to_200.png)

## Database Schema (ERD)

Updated PostgreSQL schema (`revoshop_db`) including `users.role` (`VARCHAR(30)`, `NOT NULL`, default `'customer'`) and foreign key relationships across `users`, `orders`, `order_items`, `products`, and `categories`.

![pgAdmin ERD](screenshots/CP3/pgadmin.png)

## Postman CRUD Verification

- **GET `/products`** — `200 OK`
- **POST `/categories`** — `201 Created`
- **PUT `/categories/<id>`** — `200 OK`
- **DELETE `/categories/<id>`** — `200 OK`
- **GET `/products/999999`** — `404 Not Found`

![Postman GET Products](<screenshots/CP3/GET(Read).png>)
![Postman POST Category](<screenshots/CP3/POST(Create).png>)
![Postman PUT Category](<screenshots/CP3/PUT(Update).png>)
![Postman DELETE Category](<screenshots/CP3/DELETE(Delete).png>)
![Postman GET Products NOT FOUND](screenshots/CP3/404_Error.png)