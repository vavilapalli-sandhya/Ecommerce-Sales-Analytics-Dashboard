import sqlite3
import pandas as pd
from pathlib import Path


# =========================================================
# 1. DATABASE CONFIGURATION
# =========================================================

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "ecommerce.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


# =========================================================
# 2. GENERAL SALES DATA
# =========================================================

def get_sales_data():

    query = """
    SELECT
        p.payment_id,
        p.order_id,
        p.payment_date,
        p.amount,
        p.payment_method,
        p.payment_status,
        o.status AS order_status,
        o.order_date,
        c.customer_id,
        c.customer_name,
        c.city

    FROM payments p

    JOIN orders o
        ON p.order_id = o.order_id

    JOIN customers c
        ON o.customer_id = c.customer_id

    ORDER BY p.payment_date
    """

    with get_connection() as conn:
        df = pd.read_sql_query(query, conn)

    return df


# =========================================================
# 3. BUSINESS KPIs
# =========================================================

def get_business_kpis():

    query = """
    SELECT

        (SELECT COUNT(DISTINCT customer_id)
         FROM customers) AS total_customers,

        (SELECT COUNT(DISTINCT order_id)
         FROM orders) AS total_orders,

        (SELECT COUNT(DISTINCT product_id)
         FROM products) AS total_products,

        (SELECT COALESCE(SUM(amount), 0)
         FROM payments
         WHERE LOWER(TRIM(payment_status)) = 'paid')
         AS total_paid_revenue,

        (SELECT COUNT(DISTINCT order_id)
         FROM payments
         WHERE LOWER(TRIM(payment_status)) = 'paid')
         AS paid_orders,

        (SELECT COALESCE(SUM(quantity), 0)
         FROM order_details)
         AS total_products_ordered

    """

    with get_connection() as conn:
        df = pd.read_sql_query(query, conn)

    return df.iloc[0].to_dict()


# =========================================================
# 4. MONTHLY REVENUE ANALYSIS
# =========================================================

def get_monthly_revenue():

    query = """
    SELECT

        strftime('%Y-%m', payment_date) AS month,

        SUM(amount) AS revenue,

        COUNT(DISTINCT order_id) AS paid_orders

    FROM payments

    WHERE LOWER(TRIM(payment_status)) = 'paid'

    GROUP BY strftime('%Y-%m', payment_date)

    ORDER BY month
    """

    with get_connection() as conn:
        df = pd.read_sql_query(query, conn)

    if not df.empty:

        df["revenue"] = pd.to_numeric(
            df["revenue"], errors="coerce"
        ).fillna(0)

        df["growth_percentage"] = (
            df["revenue"].pct_change() * 100
        )

    return df


# =========================================================
# 5. CATEGORY REVENUE
# =========================================================

def get_category_revenue():

    query = """
    SELECT

        pr.category,

        SUM(od.quantity * od.unit_price) AS revenue,

        SUM(od.quantity) AS quantity_sold

    FROM order_details od

    JOIN products pr
        ON od.product_id = pr.product_id

    JOIN orders o
        ON od.order_id = o.order_id

    WHERE o.status IN ('Delivered', 'Shipped')

    AND EXISTS (
        SELECT 1
        FROM payments p
        WHERE p.order_id = o.order_id
        AND LOWER(TRIM(p.payment_status)) = 'paid'
    )

    GROUP BY pr.category

    ORDER BY revenue DESC
    """

    with get_connection() as conn:
        df = pd.read_sql_query(query, conn)

    return df


# =========================================================
# 6. TOP SELLING PRODUCTS
# =========================================================

def get_top_products():

    query = """
    SELECT

        pr.product_id,

        pr.product_name,

        pr.category,

        SUM(od.quantity) AS quantity_sold,

        SUM(od.quantity * od.unit_price) AS revenue

    FROM order_details od

    JOIN products pr
        ON od.product_id = pr.product_id

    JOIN orders o
        ON od.order_id = o.order_id

    WHERE o.status IN ('Delivered', 'Shipped')

    AND EXISTS (
        SELECT 1
        FROM payments p
        WHERE p.order_id = o.order_id
        AND LOWER(TRIM(p.payment_status)) = 'paid'
    )

    GROUP BY pr.product_id, pr.product_name, pr.category

    ORDER BY quantity_sold DESC

    LIMIT 10
    """

    with get_connection() as conn:
        df = pd.read_sql_query(query, conn)

    return df


# =========================================================
# 7. BOTTOM SELLING PRODUCTS
# =========================================================

def get_bottom_products():

    query = """
    SELECT

        pr.product_id,

        pr.product_name,

        pr.category,

        COALESCE(SUM(od.quantity), 0) AS quantity_sold,

        COALESCE(
            SUM(od.quantity * od.unit_price), 0
        ) AS revenue

    FROM products pr

    LEFT JOIN order_details od
        ON pr.product_id = od.product_id

    LEFT JOIN orders o
        ON od.order_id = o.order_id
        AND o.status IN ('Delivered', 'Shipped')

    WHERE o.order_id IS NULL
       OR EXISTS (
            SELECT 1
            FROM payments p
            WHERE p.order_id = o.order_id
            AND LOWER(TRIM(p.payment_status)) = 'paid'
       )

    GROUP BY pr.product_id, pr.product_name, pr.category

    ORDER BY quantity_sold ASC

    LIMIT 10
    """

    with get_connection() as conn:
        df = pd.read_sql_query(query, conn)

    return df


# =========================================================
# 8. CUSTOMER SPENDING ANALYSIS
# =========================================================

def get_top_customers():

    query = """
    SELECT

        c.customer_id,

        c.customer_name,

        c.city,

        COUNT(DISTINCT p.order_id) AS total_orders,

        SUM(p.amount) AS total_spending,

        MAX(p.payment_date) AS last_purchase_date

    FROM customers c

    JOIN orders o
        ON c.customer_id = o.customer_id

    JOIN payments p
        ON o.order_id = p.order_id

    WHERE LOWER(TRIM(p.payment_status)) = 'paid'

    GROUP BY c.customer_id, c.customer_name, c.city

    ORDER BY total_spending DESC

    LIMIT 10
    """

    with get_connection() as conn:
        df = pd.read_sql_query(query, conn)

    return df


# =========================================================
# 9. NEW VS RETURNING CUSTOMERS
# =========================================================

def get_customer_type_analysis():

    query = """
    WITH customer_orders AS (

        SELECT

            o.customer_id,

            COUNT(DISTINCT o.order_id) AS total_orders

        FROM orders o

        JOIN payments p
            ON o.order_id = p.order_id

        WHERE LOWER(TRIM(p.payment_status)) = 'paid'

        GROUP BY o.customer_id

    )

    SELECT

        CASE

            WHEN total_orders = 1
            THEN 'New Customers'

            ELSE 'Returning Customers'

        END AS customer_type,

        COUNT(*) AS customer_count

    FROM customer_orders

    GROUP BY customer_type

    """

    with get_connection() as conn:
        df = pd.read_sql_query(query, conn)

    return df


# =========================================================
# 10. RFM CUSTOMER SEGMENTATION
# =========================================================

def get_rfm_segmentation():

    query = """
    SELECT

        c.customer_id,

        c.customer_name,

        c.city,

        MAX(p.payment_date) AS last_purchase_date,

        COUNT(DISTINCT p.order_id) AS frequency,

        SUM(p.amount) AS monetary

    FROM customers c

    JOIN orders o
        ON c.customer_id = o.customer_id

    JOIN payments p
        ON o.order_id = p.order_id

    WHERE LOWER(TRIM(p.payment_status)) = 'paid'

    GROUP BY c.customer_id, c.customer_name, c.city

    """

    with get_connection() as conn:
        df = pd.read_sql_query(query, conn)

    if df.empty:
        return df

    df["last_purchase_date"] = pd.to_datetime(
        df["last_purchase_date"],
        errors="coerce"
    )

    reference_date = (
        df["last_purchase_date"].max()
        + pd.Timedelta(days=1)
    )

    df["recency"] = (
        reference_date - df["last_purchase_date"]
    ).dt.days

    # RFM scores
    df["R_score"] = pd.qcut(
        df["recency"].rank(method="first"),
        4,
        labels=[4, 3, 2, 1]
    ).astype(int)

    df["F_score"] = pd.qcut(
        df["frequency"].rank(method="first"),
        4,
        labels=[1, 2, 3, 4]
    ).astype(int)

    df["M_score"] = pd.qcut(
        df["monetary"].rank(method="first"),
        4,
        labels=[1, 2, 3, 4]
    ).astype(int)

    df["RFM_score"] = (
        df["R_score"]
        + df["F_score"]
        + df["M_score"]
    )

    def assign_segment(score):

        if score >= 10:
            return "Champions"

        elif score >= 8:
            return "Loyal Customers"

        elif score >= 6:
            return "Potential Loyalists"

        elif score >= 4:
            return "At Risk"

        else:
            return "Needs Attention"

    df["segment"] = df["RFM_score"].apply(
        assign_segment
    )

    return df


# =========================================================
# 11. ORDER STATUS ANALYSIS
# =========================================================

def get_order_status_summary():

    query = """
    SELECT

        status,

        COUNT(*) AS total_orders

    FROM orders

    GROUP BY status

    ORDER BY total_orders DESC

    """

    with get_connection() as conn:
        df = pd.read_sql_query(query, conn)

    return df


# =========================================================
# 12. PAYMENT METHOD ANALYSIS
# =========================================================

def get_payment_method_summary():

    query = """
    SELECT

        payment_method,

        COUNT(*) AS transactions,

        SUM(amount) AS revenue

    FROM payments

    WHERE LOWER(TRIM(payment_status)) = 'paid'

    GROUP BY payment_method

    ORDER BY revenue DESC

    """

    with get_connection() as conn:
        df = pd.read_sql_query(query, conn)

    return df


# =========================================================
# 13. CITY-WISE CUSTOMER ANALYSIS
# =========================================================

def get_city_analysis():

    query = """
    SELECT

        c.city,

        COUNT(DISTINCT c.customer_id) AS customers,

        COUNT(DISTINCT o.order_id) AS orders

    FROM customers c

    LEFT JOIN orders o
        ON c.customer_id = o.customer_id

    GROUP BY c.city

    ORDER BY customers DESC

    """

    with get_connection() as conn:
        df = pd.read_sql_query(query, conn)

    return df


# =========================================================
# 14. STOCK ANALYSIS
# =========================================================

def get_stock_analysis():

    query = """
    SELECT

        product_name,

        category,

        stock,

        price

    FROM products

    ORDER BY stock ASC

    """

    with get_connection() as conn:
        df = pd.read_sql_query(query, conn)

    return df


# =========================================================
# 15. EXECUTION TEST
# =========================================================

if __name__ == "__main__":

    print("\n========== BUSINESS KPIs ==========")
    print(get_business_kpis())

    print("\n========== MONTHLY REVENUE ==========")
    print(get_monthly_revenue())

    print("\n========== CATEGORY REVENUE ==========")
    print(get_category_revenue())

    print("\n========== TOP PRODUCTS ==========")
    print(get_top_products())

    print("\n========== BOTTOM PRODUCTS ==========")
    print(get_bottom_products())

    print("\n========== TOP CUSTOMERS ==========")
    print(get_top_customers())

    print("\n========== CUSTOMER TYPES ==========")
    print(get_customer_type_analysis())

    print("\n========== RFM SEGMENTATION ==========")
    print(get_rfm_segmentation())

    print("\n========== ORDER STATUS ==========")
    print(get_order_status_summary())

    print("\n========== PAYMENT METHODS ==========")
    print(get_payment_method_summary())

    print("\n========== CITY ANALYSIS ==========")
    print(get_city_analysis())

    print("\n========== STOCK ANALYSIS ==========")
    print(get_stock_analysis())

    print("\nAnalysis completed successfully!")