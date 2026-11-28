-- RevoShop Realistic Sample Data

-- 1. Categories
INSERT INTO categories (name, description) VALUES
    ('Electronics', 'Audio gear, peripherals, and smart accessories'),
    ('Streetwear & Apparel', 'Everyday hoodies, jackets, and oversized essentials'),
    ('Home & Desk Setup', 'Ergonomic accessories, lighting, and desk organization'),
    ('Footwear', 'Daily sneakers and lifestyle footwear');

-- 2. Users (no role column)
INSERT INTO users (full_name, email, password_hash, phone_number, shipping_address) VALUES
    ('Bima Nurrohim', 'bima.nurrohim@example.com', '$2b$12$KIX9x8mN1pQrStUvWxYzA.hashedpass01', '+62-812-3456-7890', 'Jl. Sudirman No. 45, Jakarta Selatan'),
    ('Ristikal Hayati', 'ristikal.hayati@example.com', '$2b$12$LMP2y9nO2qRsTuVwXyZaB.hashedpass02', '+62-852-5000-2626', 'Jl. Raya Serpong No. 18, Tangerang'),
    ('Arif Pratama', 'arif.pratama@example.com', '$2b$12$QRS3z0oP3rStUvWxYzAbC.hashedpass03', '+62-813-9876-5432', 'Jl. Dago No. 112, Bandung'),
    ('Nadia Putri', 'nadia.putri@example.com', '$2b$12$TUV4a1pQ4sTuVwXyZaBcD.hashedpass04', '+62-878-1122-3344', 'Jl. Malioboro No. 88, Yogyakarta'),
    ('Dimas Saputra', 'dimas.saputra@example.com', '$2b$12$WXY5b2qR5tUvWxYzAbCdE.hashedpass05', NULL, 'Jl. Tunjungan No. 24, Surabaya');

-- 3. Products
INSERT INTO products (category_id, name, sku, description, price, stock_quantity) VALUES
    (1, 'Wireless Noise-Cancelling Headphones', 'ELEC-ANC-001', 'Over-ear Bluetooth 5.3 headphones with 40-hour battery life', 149.99, 35),
    (1, '75% Mechanical Keyboard (Tactile)', 'ELEC-KBD-002', 'Hot-swappable aluminum mechanical keyboard with PBT keycaps', 119.50, 22),
    (1, 'USB-C 7-in-1 Aluminum Hub', 'ELEC-HUB-003', '4K HDMI, 100W PD pass-through, SD card reader, and USB 3.2 ports', 44.00, 60),
    (2, 'Heavyweight Boxy Hoodie - Charcoal', 'APRL-HOD-101', '480gsm combed cotton fleece oversized pullover hoodie', 68.00, 50),
    (2, 'Motorsport Colorblock Windbreaker', 'APRL-JKT-102', 'Water-resistant nylon shell jacket with embroidered chest patch', 95.00, 18),
    (3, 'Minimalist Aluminum Monitor Riser', 'DESK-RSR-201', 'Matte black desk shelf supporting dual monitors up to 25kg', 54.99, 40),
    (3, 'Warm LED Desk Light Bar', 'DESK-LGT-202', 'Asymmetric optical screen bar with stepless dimming', 39.99, 45),
    (4, 'Retro Court Leather Sneakers', 'FOOT-SNK-301', 'Low-top full-grain leather sneakers with cushioned gum sole', 89.00, 28);

-- 4. Orders
INSERT INTO orders (user_id, status, total_amount, order_date) VALUES
    (1, 'delivered', 269.49, '2026-11-10 10:15:00+07'),
    (2, 'shipped',   163.00, '2026-11-18 14:40:00+07'),
    (3, 'paid',      149.99, '2026-11-22 19:05:00+07'),
    (1, 'paid',       94.98, '2026-11-25 09:30:00+07'),
    (4, 'pending',   184.00, '2026-11-27 21:12:00+07');

-- 5. Order Items (linking orders and products)
INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
    (1, 1, 1, 149.99),
    (1, 2, 1, 119.50),
    (2, 5, 1, 95.00),
    (2, 4, 1, 68.00),
    (3, 1, 1, 149.99),
    (4, 6, 1, 54.99),
    (4, 7, 1, 39.99),
    (5, 5, 1, 95.00),
    (5, 8, 1, 89.00);
