CREATE DATABASE IF NOT EXISTS supermarket;
USE supermarket;

CREATE TABLE products (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    stock INT NOT NULL
);

CREATE TABLE sales (
    id INT PRIMARY KEY AUTO_INCREMENT,
    total_amount DECIMAL(10,2) NOT NULL,
    sale_date DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE sale_items (
    id INT PRIMARY KEY AUTO_INCREMENT,
    sale_id INT,
    product_id INT,
    quantity INT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (sale_id) REFERENCES sales(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- Insert sample products
INSERT INTO products (name, price, stock) VALUES
('Rice 1kg', 2.50, 100),
('Sugar 1kg', 1.80, 80),
('Milk 1L', 1.20, 50),
('Bread', 1.00, 30),
('Eggs 12pcs', 2.00, 40),
('Butter 250g', 3.50, 25),
('Cheese 200g', 4.00, 20),
('Chicken 1kg', 8.00, 15),
('Apple 1kg', 3.00, 35),
('Banana 1kg', 1.50, 45);
