# RevoShop Database Design & Validation

Relational PostgreSQL database schema, realistic seed data, and validation queries powering the RevoShop e-commerce backend.

## Database Structure
- `users` — Customer account records
- `categories` — Product category classifications
- `products` — Store catalog items linked to categories
- `orders` — Customer purchase orders
- `order_items` — Junction table resolving the many-to-many relationship between orders and products

## Local Setup Instructions

1. **Create the database** in pgAdmin 4 (or via `psql`):
   ```sql
   CREATE DATABASE revoshop_db;