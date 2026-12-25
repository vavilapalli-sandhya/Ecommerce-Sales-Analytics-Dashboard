import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "ecommerce.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def get_sales_data():
    conn = get_connection()

    query = """
    SELECT
        p.payment_date,
        p.amount,
        p.payment_method,
        p.payment_status,
        o.status AS order_status,
        c.customer_name,
        c.city
    FROM payments p
    JOIN orders o
        ON p.order_id = o.order_id
    JOIN customers c
        ON o.customer_id = c.customer_id
    """

    df = pd.read_sql_query(query, conn)
    conn.close()

    return df


def get_category_revenue():
    conn = get_connection()

    query = """
    SELECT
        pr.category,
        SUM(od.quantity * od.unit_price) AS revenue
    FROM order_details od
    JOIN products pr
        ON od.product_id = pr.product_id
    JOIN orders o
        ON od.order_id = o.order_id
    WHERE o.status IN ('Delivered', 'Shipped')
    GROUP BY pr.category
    ORDER BY revenue DESC
    """

    df = pd.read_sql_query(query, conn)
    conn.close()

    return df


def get_top_products():
    conn = get_connection()

    query = """
    SELECT
        pr.product_name,
        SUM(od.quantity) AS quantity_sold
    FROM order_details od
    JOIN products pr
        ON od.product_id = pr.product_id
    JOIN orders o
        ON od.order_id = o.order_id
    WHERE o.status IN ('Delivered', 'Shipped')
    GROUP BY pr.product_id, pr.product_name
    ORDER BY quantity_sold DESC
    LIMIT 5
    """

    df = pd.read_sql_query(query, conn)
    conn.close()

    return df


if __name__ == "__main__":

    sales_df = get_sales_data()
    category_df = get_category_revenue()
    products_df = get_top_products()

    print("\nSALES DATA")
    print(sales_df.head())

    print("\nCATEGORY REVENUE")
    print(category_df)

    print("\nTOP SELLING PRODUCTS")
    print(products_df)