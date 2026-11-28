# RevoShop database

Relational PostgreSQL database schema, realistic seed data, and validation queries powering the RevoShopc e-commerce backend.

## Database Structure
- `users` — Customer account records
- `categories` — Product category classifications
- `products` — Store catalog items linked to categories
- `orders` — Customer purchase orders
- `order_items` — Junction table resolving the many-to-many relationship between orders and products

## Files in this repo

- `schema.sql` — creates the `users`, `categories`, `products`, `orders`, and `order_items` tables along with their primary keys, foreign keys, and check constraints. (Note: `users.role` is left out on purpose here and will be added later in Checkpoint 2.)
- `seed.sql` — inserts sample records across all five tables so we have realistic data to test with.
- `queries.sql` — a few validation queries checking joins, filtering (`WHERE`), sorting (`ORDER BY`), and row limits (`LIMIT`).

## Local Setup Instructions

1. **Create the database** in pgAdmin 4 (or via `psql`):
   ```sql
   CREATE DATABASE revoshop_db;
   
2. **Build the tables**
   ```bash
   psql -U postgres -d revoshop_db -f schema.sql
   
3. **Load sample data** into `users`, `categories`, `products`, `orders`, and `order_items`:
   ```bash
   psql -U postgres -d revoshop_db -f seed.sql
   
4. **Run the validation queries:**
   ```bash
   psql -U postgres -d revoshop_db -f queries.sql