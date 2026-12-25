import sqlite3
import random
from datetime import datetime, timedelta
from pathlib import Path

# Database location
DB_PATH = Path(__file__).resolve().parent.parent / "data" / "ecommerce.db"

random.seed(42)

# Sample data
first_names = [
    "Rahul", "Priya", "Arun", "Sneha", "Kiran",
    "Anjali", "Vijay", "Divya", "Ravi", "Meena"
]

last_names = [
    "Kumar", "Sharma", "Reddy", "Patel", "Rao",
    "Verma", "Gupta", "Singh", "Das", "Naidu"
]

cities = [
    "Hyderabad", "Visakhapatnam", "Chennai",
    "Bangalore", "Mumbai", "Delhi", "Pune",
    "Vijayawada", "Kolkata", "Srikakulam"
]

categories = {
    "Electronics": ["Laptop", "Mobile", "Headphones", "Keyboard", "Mouse"],
    "Fashion": ["Shirt", "Jeans", "Dress", "Shoes", "Watch"],
    "Home": ["Chair", "Table", "Lamp", "Sofa", "Bedsheet"],
    "Books": ["Python Book", "SQL Book", "Novel", "DSA Book"],
    "Sports": ["Football", "Bat", "Racket", "Gym Bag"]
}

payment_methods = ["UPI", "Credit Card", "Debit Card", "Net Banking"]
statuses = ["Delivered", "Shipped", "Pending", "Cancelled"]

# Connect to database
conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")
cursor = conn.cursor()
cursor.execute("DELETE FROM order_details")
cursor.execute("DELETE FROM payments")
cursor.execute("DELETE FROM orders")
cursor.execute("DELETE FROM products")
cursor.execute("DELETE FROM customers")

conn.commit()

# Generate 500 customers
customers = []

for i in range(1, 501):
    name = random.choice(first_names) + " " + random.choice(last_names)
    email = f"customer{i}@example.com"
    city = random.choice(cities)

    reg_date = datetime(2024, 1, 1) + timedelta(
        days=random.randint(0, 700)
    )

    customers.append((
        i, name, email, city, reg_date.strftime("%Y-%m-%d")
    ))

cursor.executemany("""
INSERT INTO customers
VALUES (?, ?, ?, ?, ?)
""", customers)

# Generate 25 products
products = []
product_id = 1

for category, names in categories.items():
    for name in names:
        products.append((
            product_id,
            name,
            category,
            random.randint(200, 50000),
            random.randint(10, 200)
        ))
        product_id += 1

cursor.executemany("""
INSERT INTO products
VALUES (?, ?, ?, ?, ?)
""", products)

# Generate 1000 orders, order details and payments
for order_id in range(1, 1001):

    customer_id = random.randint(1, 500)

    order_date = datetime(2025, 1, 1) + timedelta(
        days=random.randint(0, 364)
    )

    status = random.choices(
        statuses,
        weights=[65, 15, 15, 5]
    )[0]

    cursor.execute("""
    INSERT INTO orders
    VALUES (?, ?, ?, ?)
    """, (
        order_id,
        customer_id,
        order_date.strftime("%Y-%m-%d"),
        status
    ))

    total_amount = 0

    # Add 1-3 products to each order
    for _ in range(random.randint(1, 3)):

        product = random.choice(products)
        quantity = random.randint(1, 3)
        unit_price = product[3]

        cursor.execute("""
        INSERT INTO order_details
        (order_id, product_id, quantity, unit_price)
        VALUES (?, ?, ?, ?)
        """, (
            order_id,
            product[0],
            quantity,
            unit_price
        ))

        total_amount += quantity * unit_price

    payment_status = (
        "Paid" if status in ["Delivered", "Shipped"]
        else "Failed" if status == "Cancelled"
        else "Pending"
    )

    cursor.execute("""
    INSERT INTO payments
    (order_id, payment_date, payment_method, amount, payment_status)
    VALUES (?, ?, ?, ?, ?)
    """, (
        order_id,
        order_date.strftime("%Y-%m-%d"),
        random.choice(payment_methods),
        total_amount,
        payment_status
    ))

# Save data
conn.commit()

print("\nSample data generated successfully!\n")

# Display record counts
tables = [
    "customers",
    "products",
    "orders",
    "order_details",
    "payments"
]

for table in tables:
    count = cursor.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    print(f"{table}: {count} records")

conn.close()

print("\nDatabase population completed!")