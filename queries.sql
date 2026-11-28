-- RevoShop Validation Queries

-- Query 1 (Required: WHERE + ORDER BY + LIMIT)
-- Top 3 highest-priced in-stock products priced under $130
SELECT
    p.id,
    p.sku,
    p.name AS product_name,
    c.name AS category_name,
    p.price,
    p.stock_quantity
FROM products p
JOIN categories c ON p.category_id = c.id
WHERE p.stock_quantity > 0
  AND p.price < 130.00
ORDER BY p.price DESC
LIMIT 3;

-- Query 2 (Required: WHERE + ORDER BY + LIMIT)
-- Most recent 2 active/completed orders
SELECT
    o.id AS order_id,
    u.full_name AS customer_name,
    o.status,
    o.total_amount,
    o.order_date
FROM orders o
JOIN users u ON o.user_id = u.id
WHERE o.status IN ('paid', 'shipped', 'delivered')
ORDER BY o.order_date DESC
LIMIT 2;

-- Query 3: Full order line-item breakdown validating many-to-many relationships
SELECT
    o.id AS order_id,
    u.full_name AS customer_name,
    p.name AS product_name,
    oi.quantity,
    oi.unit_price,
    (oi.quantity * oi.unit_price) AS line_subtotal
FROM order_items oi
JOIN orders o ON oi.order_id = o.id
JOIN users u ON o.user_id = u.id
JOIN products p ON oi.product_id = p.id
ORDER BY o.id ASC, oi.id ASC;
