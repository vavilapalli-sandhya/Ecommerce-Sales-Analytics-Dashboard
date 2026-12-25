-- ==========================================
-- E-COMMERCE SALES AND CUSTOMER ANALYTICS
-- SQL BUSINESS ANALYSIS
-- ==========================================

-- 1. Total number of customers
SELECT COUNT(*) AS total_customers
FROM customers;

-- 2. Total number of products
SELECT COUNT(*) AS total_products
FROM products;

-- 3. Total number of orders
SELECT COUNT(*) AS total_orders
FROM orders;

-- 4. Total revenue from paid orders
SELECT ROUND(SUM(amount), 2) AS total_revenue
FROM payments
WHERE payment_status = 'Paid';

-- 5. Number of orders by status
SELECT status, COUNT(*) AS order_count
FROM orders
GROUP BY status
ORDER BY order_count DESC;

-- 6. Total products in each category
SELECT category, COUNT(*) AS product_count
FROM products
GROUP BY category
ORDER BY product_count DESC;

-- 7. Revenue by product category
SELECT
    p.category,
    ROUND(SUM(od.quantity * od.unit_price), 2) AS revenue
FROM order_details od
JOIN products p
    ON od.product_id = p.product_id
JOIN orders o
    ON od.order_id = o.order_id
WHERE o.status IN ('Delivered', 'Shipped')
GROUP BY p.category
ORDER BY revenue DESC;

-- 8. Top 5 selling products
SELECT
    p.product_name,
    SUM(od.quantity) AS total_quantity_sold
FROM order_details od
JOIN products p
    ON od.product_id = p.product_id
JOIN orders o
    ON od.order_id = o.order_id
WHERE o.status IN ('Delivered', 'Shipped')
GROUP BY p.product_id, p.product_name
ORDER BY total_quantity_sold DESC
LIMIT 5;

-- 9. Top 5 customers by spending
SELECT
    c.customer_name,
    ROUND(SUM(p.amount), 2) AS total_spending
FROM customers c
JOIN orders o
    ON c.customer_id = o.customer_id
JOIN payments p
    ON o.order_id = p.order_id
WHERE p.payment_status = 'Paid'
GROUP BY c.customer_id, c.customer_name
ORDER BY total_spending DESC
LIMIT 5;

-- 10. Monthly sales trend
SELECT
    strftime('%Y-%m', payment_date) AS sales_month,
    ROUND(SUM(amount), 2) AS monthly_revenue
FROM payments
WHERE payment_status = 'Paid'
GROUP BY sales_month
ORDER BY sales_month;

-- 11. Average order value
SELECT
    ROUND(AVG(amount), 2) AS average_order_value
FROM payments
WHERE payment_status = 'Paid';

-- 12. Customer count by city
SELECT
    city,
    COUNT(*) AS customer_count
FROM customers
GROUP BY city
ORDER BY customer_count DESC;

-- 13. Most popular payment method
SELECT
    payment_method,
    COUNT(*) AS transaction_count
FROM payments
WHERE payment_status = 'Paid'
GROUP BY payment_method
ORDER BY transaction_count DESC;

-- 14. Customers with more than 3 orders
SELECT
    c.customer_name,
    COUNT(o.order_id) AS total_orders
FROM customers c
JOIN orders o
    ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.customer_name
HAVING COUNT(o.order_id) > 3
ORDER BY total_orders DESC;

-- 15. Products priced above average
SELECT
    product_name,
    category,
    price
FROM products
WHERE price > (
    SELECT AVG(price)
    FROM products
)
ORDER BY price DESC;

-- 16. Rank customers by spending
WITH customer_sales AS (
    SELECT
        c.customer_id,
        c.customer_name,
        SUM(p.amount) AS total_spending
    FROM customers c
    JOIN orders o
        ON c.customer_id = o.customer_id
    JOIN payments p
        ON o.order_id = p.order_id
    WHERE p.payment_status = 'Paid'
    GROUP BY c.customer_id, c.customer_name
)
SELECT
    customer_name,
    ROUND(total_spending, 2) AS total_spending,
    RANK() OVER (
        ORDER BY total_spending DESC
    ) AS customer_rank
FROM customer_sales
ORDER BY customer_rank
LIMIT 10;

-- 17. Repeat customers
SELECT
    c.customer_name,
    COUNT(o.order_id) AS order_count
FROM customers c
JOIN orders o
    ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.customer_name
HAVING COUNT(o.order_id) > 1
ORDER BY order_count DESC;

-- 18. Revenue by payment method
SELECT
    payment_method,
    ROUND(SUM(amount), 2) AS revenue
FROM payments
WHERE payment_status = 'Paid'
GROUP BY payment_method
ORDER BY revenue DESC;

-- 19. Delivered orders by city
SELECT
    c.city,
    COUNT(o.order_id) AS delivered_orders
FROM customers c
JOIN orders o
    ON c.customer_id = o.customer_id
WHERE o.status = 'Delivered'
GROUP BY c.city
ORDER BY delivered_orders DESC;

-- 20. Monthly order count
SELECT
    strftime('%Y-%m', order_date) AS order_month,
    COUNT(*) AS total_orders
FROM orders
GROUP BY order_month
ORDER BY order_month;