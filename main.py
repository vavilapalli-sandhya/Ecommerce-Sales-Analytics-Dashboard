import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

from src.analysis import (
    get_sales_data,
    get_category_revenue,
    get_top_products
)

from pathlib import Path

OUTPUT_DIR = Path(__file__).resolve().parent / "visualizations"
OUTPUT_DIR.mkdir(exist_ok=True)

sns.set_theme(style="whitegrid")

# Load data
sales = get_sales_data()
category = get_category_revenue()
products = get_top_products()

# 1. Monthly Revenue
sales["payment_date"] = pd.to_datetime(sales["payment_date"])

monthly = (
    sales[sales["payment_status"] == "Paid"]
    .groupby(sales["payment_date"].dt.to_period("M"))["amount"]
    .sum()
)

plt.figure(figsize=(12, 5))
monthly.plot(kind="line", marker="o")
plt.title("Monthly Revenue Trend")
plt.xlabel("Month")
plt.ylabel("Revenue")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "monthly_revenue.png")
plt.close()

# 2. Category Revenue
plt.figure(figsize=(9, 5))
sns.barplot(data=category, x="category", y="revenue")
plt.title("Revenue by Product Category")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "category_revenue.png")
plt.close()

# 3. Top Selling Products
plt.figure(figsize=(9, 5))
sns.barplot(data=products, x="quantity_sold", y="product_name")
plt.title("Top 5 Selling Products")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "top_products.png")
plt.close()

# 4. Payment Method Distribution
paid_sales = sales[sales["payment_status"] == "Paid"]

payment_counts = paid_sales["payment_method"].value_counts()

plt.figure(figsize=(7, 7))
plt.pie(
    payment_counts,
    labels=payment_counts.index,
    autopct="%1.1f%%",
    startangle=90
)
plt.title("Payment Method Distribution")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "payment_methods.png")
plt.close()

# 5. Orders by Status
plt.figure(figsize=(8, 5))
sns.countplot(data=sales, x="order_status")
plt.title("Orders by Status")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "order_status.png")
plt.close()

print("All visualizations generated successfully!")
print("Check the visualizations folder.")