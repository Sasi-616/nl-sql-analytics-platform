CREATE DATABASE IF NOT EXISTS nl_sql_analytics;
USE nl_sql_analytics;

DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id INT PRIMARY KEY AUTO_INCREMENT,
    customer_name VARCHAR(120) NOT NULL,
    region VARCHAR(60) NOT NULL,
    segment VARCHAR(60) NOT NULL,
    created_at DATE NOT NULL
);

CREATE TABLE products (
    product_id INT PRIMARY KEY AUTO_INCREMENT,
    product_name VARCHAR(140) NOT NULL,
    category VARCHAR(80) NOT NULL,
    unit_cost DECIMAL(12,2) NOT NULL,
    unit_price DECIMAL(12,2) NOT NULL
);

CREATE TABLE orders (
    order_id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id INT NOT NULL,
    order_date DATE NOT NULL,
    status VARCHAR(40) NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE order_items (
    order_item_id INT PRIMARY KEY AUTO_INCREMENT,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    discount DECIMAL(5,2) NOT NULL DEFAULT 0,
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

INSERT INTO customers (customer_name, region, segment, created_at) VALUES
('Acme Retail', 'North', 'Enterprise', '2024-01-12'),
('Blue Peak Stores', 'West', 'SMB', '2024-02-02'),
('Cedar Wholesale', 'South', 'Enterprise', '2024-02-14'),
('Delta Online', 'East', 'Digital', '2024-03-01'),
('Evergreen Market', 'North', 'SMB', '2024-03-19'),
('Fusion Traders', 'West', 'Enterprise', '2024-04-05');

INSERT INTO products (product_name, category, unit_cost, unit_price) VALUES
('Laptop Pro 14', 'Electronics', 780.00, 1199.00),
('Wireless Headset', 'Electronics', 45.00, 129.00),
('Standing Desk', 'Furniture', 210.00, 459.00),
('Ergonomic Chair', 'Furniture', 160.00, 349.00),
('Analytics Suite License', 'Software', 12.00, 79.00),
('Security Suite License', 'Software', 18.00, 99.00);

INSERT INTO orders (customer_id, order_date, status) VALUES
(1, '2025-01-05', 'Completed'), (2, '2025-01-19', 'Completed'),
(3, '2025-02-07', 'Completed'), (4, '2025-02-21', 'Completed'),
(5, '2025-03-03', 'Completed'), (6, '2025-03-18', 'Completed'),
(1, '2025-04-04', 'Completed'), (2, '2025-04-16', 'Completed'),
(3, '2025-05-11', 'Completed'), (4, '2025-05-28', 'Completed'),
(5, '2025-06-08', 'Completed'), (6, '2025-06-20', 'Completed');

INSERT INTO order_items (order_id, product_id, quantity, discount) VALUES
(1, 1, 4, 0.05), (1, 5, 30, 0.00),
(2, 2, 18, 0.03), (2, 4, 6, 0.04),
(3, 3, 8, 0.08), (3, 6, 40, 0.02),
(4, 1, 3, 0.00), (4, 5, 55, 0.05),
(5, 4, 9, 0.05), (5, 2, 25, 0.00),
(6, 3, 10, 0.07), (6, 6, 60, 0.03),
(7, 1, 6, 0.06), (7, 5, 80, 0.04),
(8, 2, 30, 0.02), (8, 4, 12, 0.05),
(9, 3, 14, 0.08), (9, 6, 75, 0.03),
(10, 1, 5, 0.04), (10, 5, 100, 0.05),
(11, 4, 15, 0.04), (11, 2, 42, 0.01),
(12, 3, 18, 0.06), (12, 6, 95, 0.02);
