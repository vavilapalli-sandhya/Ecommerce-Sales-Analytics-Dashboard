import sqlite3
from pathlib import Path
from datetime import datetime

import pandas as pd
import matplotlib.pyplot as plt

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    Image,
)

# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "ecommerce.db"
REPORT_DIR = BASE_DIR / "reports"
CHART_DIR = REPORT_DIR / "charts"

REPORT_DIR.mkdir(exist_ok=True)
CHART_DIR.mkdir(exist_ok=True)

PDF_PATH = REPORT_DIR / "Ecommerce_Business_Analytics_Report.pdf"

# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

if not DB_PATH.exists():
    raise FileNotFoundError(f"Database not found: {DB_PATH}")

conn = sqlite3.connect(DB_PATH)

# --------------------------------------------------
# FETCH DATA
# --------------------------------------------------

customers = pd.read_sql("SELECT * FROM customers", conn)
products = pd.read_sql("SELECT * FROM products", conn)
orders = pd.read_sql("SELECT * FROM orders", conn)
details = pd.read_sql("SELECT * FROM order_details", conn)
payments = pd.read_sql("SELECT * FROM payments", conn)

conn.close()

payments["payment_status"] = (
    payments["payment_status"].astype(str).str.strip().str.lower()
)

orders["status"] = (
    orders["status"].astype(str).str.strip().str.lower()
)

paid_payments = payments[
    payments["payment_status"] == "paid"
].copy()

# --------------------------------------------------
# BUSINESS KPIs
# --------------------------------------------------

total_customers = customers["customer_id"].nunique()
total_orders = orders["order_id"].nunique()
total_products = products["product_id"].nunique()

total_revenue = paid_payments["amount"].sum()
paid_orders = paid_payments["order_id"].nunique()

average_order_value = (
    total_revenue / paid_orders if paid_orders else 0
)

total_units = details["quantity"].sum()

# --------------------------------------------------
# MONTHLY REVENUE
# --------------------------------------------------

paid_monthly = paid_payments.copy()

paid_monthly["month"] = pd.to_datetime(
    paid_monthly["payment_date"]
).dt.to_period("M").astype(str)

monthly_revenue = (
    paid_monthly.groupby("month")["amount"]
    .sum()
    .reset_index()
    .sort_values("month")
)

monthly_revenue["growth"] = (
    monthly_revenue["amount"].pct_change() * 100
)

# --------------------------------------------------
# CATEGORY REVENUE
# --------------------------------------------------

valid_orders = orders[
    orders["status"].isin(["shipped", "delivered"])
]["order_id"]

valid_paid_orders = paid_payments[
    paid_payments["order_id"].isin(valid_orders)
]["order_id"].unique()

category_data = details[
    details["order_id"].isin(valid_paid_orders)
].merge(products, on="product_id")

category_revenue = (
    category_data.assign(
        revenue=category_data["quantity"] * category_data["unit_price"]
    )
    .groupby("category")["revenue"]
    .sum()
    .reset_index()
    .sort_values("revenue", ascending=False)
)

# --------------------------------------------------
# TOP PRODUCTS
# --------------------------------------------------

product_sales = (
    category_data.groupby("product_name")
    .agg(
        quantity_sold=("quantity", "sum"),
        revenue=("unit_price", lambda x: 0),
    )
    .reset_index()
)

# Calculate product revenue separately
product_revenue = (
    category_data.assign(
        revenue=category_data["quantity"] * category_data["unit_price"]
    )
    .groupby("product_name")["revenue"]
    .sum()
)

product_sales["revenue"] = product_sales["product_name"].map(
    product_revenue
)

top_products = product_sales.sort_values(
    "quantity_sold", ascending=False
).head(5)

# --------------------------------------------------
# CUSTOMER ANALYSIS
# --------------------------------------------------

customer_orders = (
    paid_payments.groupby("order_id")["amount"].sum()
    .reset_index()
    .merge(orders[["order_id", "customer_id"]], on="order_id")
)

customer_summary = (
    customer_orders.groupby("customer_id")
    .agg(
        order_count=("order_id", "nunique"),
        total_spent=("amount", "sum"),
    )
    .reset_index()
    .merge(customers[["customer_id", "customer_name"]], on="customer_id")
)

one_time = (customer_summary["order_count"] == 1).sum()
returning = (customer_summary["order_count"] > 1).sum()

top_customers = customer_summary.sort_values(
    "total_spent", ascending=False
).head(5)

# --------------------------------------------------
# ORDER AND PAYMENT ANALYSIS
# --------------------------------------------------

order_status = (
    orders["status"].value_counts().reset_index()
)

order_status.columns = ["status", "count"]

payment_methods = (
    paid_payments.groupby("payment_method")["amount"]
    .sum()
    .reset_index()
    .sort_values("amount", ascending=False)
)

# --------------------------------------------------
# INVENTORY ANALYSIS
# --------------------------------------------------

low_stock = products[
    products["stock"] <= 50
].sort_values("stock")

# --------------------------------------------------
# CHART GENERATION
# --------------------------------------------------

def save_chart(fig, filename):
    path = CHART_DIR / filename
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return str(path)


# Monthly revenue chart
fig, ax = plt.subplots(figsize=(8, 3.5))
ax.plot(
    monthly_revenue["month"],
    monthly_revenue["amount"],
    marker="o",
)
ax.set_title("Monthly Paid Revenue")
ax.set_xlabel("Month")
ax.set_ylabel("Revenue (INR)")
ax.tick_params(axis="x", rotation=45)
monthly_chart = save_chart(fig, "monthly_revenue.png")


# Category revenue chart
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.bar(
    category_revenue["category"],
    category_revenue["revenue"],
)
ax.set_title("Revenue by Product Category")
ax.set_ylabel("Revenue (INR)")
ax.tick_params(axis="x", rotation=20)
category_chart = save_chart(fig, "category_revenue.png")


# Top products chart
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.barh(
    top_products["product_name"],
    top_products["quantity_sold"],
)
ax.invert_yaxis()
ax.set_title("Top 5 Products by Quantity Sold")
ax.set_xlabel("Quantity Sold")
product_chart = save_chart(fig, "top_products.png")


# Customer type chart
fig, ax = plt.subplots(figsize=(5, 3.5))
ax.pie(
    [one_time, returning],
    labels=["One-time Purchasers", "Returning Customers"],
    autopct="%1.1f%%",
    startangle=90,
)
ax.set_title("Customer Purchase Behaviour")
customer_chart = save_chart(fig, "customer_types.png")


# --------------------------------------------------
# PDF STYLES
# --------------------------------------------------

styles = getSampleStyleSheet()

styles.add(ParagraphStyle(
    name="ReportTitle",
    parent=styles["Title"],
    fontSize=25,
    leading=32,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#17365D"),
    spaceAfter=15,
))

styles.add(ParagraphStyle(
    name="SectionHeading",
    parent=styles["Heading1"],
    fontSize=17,
    textColor=colors.HexColor("#17365D"),
    spaceBefore=10,
    spaceAfter=12,
))

styles.add(ParagraphStyle(
    name="ReportBody",
    parent=styles["BodyText"],
    fontSize=10,
    leading=15,
    spaceAfter=8,
))

styles.add(ParagraphStyle(
    name="CoverSubtitle",
    parent=styles["Normal"],
    fontSize=13,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#555555"),
))

# --------------------------------------------------
# PDF TABLE HELPER
# --------------------------------------------------

def create_table(data, widths=None):
    table = Table(data, colWidths=widths, repeatRows=1)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CCCCCC")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor("#F1F5F9"),
        ]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))

    return table


def money(value):
    return f"₹{value:,.2f}"


# --------------------------------------------------
# BUSINESS INSIGHTS
# --------------------------------------------------

best_month = monthly_revenue.loc[
    monthly_revenue["amount"].idxmax()
] if not monthly_revenue.empty else None

best_category = category_revenue.iloc[0] if not category_revenue.empty else None

best_product = top_products.iloc[0] if not top_products.empty else None

insights = [
    f"The business generated {money(total_revenue)} in total paid revenue.",
    f"The business recorded {paid_orders:,} orders with paid payments.",
    f"The average paid order value was {money(average_order_value)}.",
    f"There are {one_time:,} one-time purchasers and {returning:,} returning customers.",
]

if best_month is not None:
    insights.append(
        f"{best_month['month']} was the highest-revenue month, "
        f"generating {money(best_month['amount'])}."
    )

if best_category is not None:
    insights.append(
        f"{best_category['category']} was the highest-revenue category."
    )

if best_product is not None:
    insights.append(
        f"{best_product['product_name']} was the top-selling product "
        f"by quantity, with {int(best_product['quantity_sold'])} units sold."
    )

if not low_stock.empty:
    insights.append(
        f"{len(low_stock)} products have stock levels of 50 units or less. "
        "These products should be reviewed for possible replenishment."
    )

# --------------------------------------------------
# BUILD PDF
# --------------------------------------------------

doc = SimpleDocTemplate(
    str(PDF_PATH),
    pagesize=A4,
    rightMargin=40,
    leftMargin=40,
    topMargin=45,
    bottomMargin=45,
)

story = []

# COVER PAGE
story.append(Spacer(1, 1.2 * inch))
story.append(Paragraph(
    "E-COMMERCE BUSINESS<br/>ANALYTICS REPORT",
    styles["ReportTitle"],
))
story.append(Spacer(1, 15))
story.append(Paragraph(
    "Sales Performance | Customer Behaviour | Product Insights",
    styles["CoverSubtitle"],
))
story.append(Spacer(1, 1.0 * inch))
story.append(Paragraph(
    "A data-driven overview of business performance and opportunities.",
    styles["CoverSubtitle"],
))
story.append(Spacer(1, 1.5 * inch))
story.append(Paragraph(
    f"Report Generated: {datetime.now().strftime('%d %B %Y')}",
    styles["CoverSubtitle"],
))
story.append(PageBreak())

# PAGE 2: BUSINESS OVERVIEW
story.append(Paragraph("1. Business Overview", styles["SectionHeading"]))

kpi_data = [
    ["Business Metric", "Value"],
    ["Total Customers", f"{total_customers:,}"],
    ["Total Orders", f"{total_orders:,}"],
    ["Total Products", f"{total_products:,}"],
    ["Paid Revenue", money(total_revenue)],
    ["Paid Orders", f"{paid_orders:,}"],
    ["Average Order Value", money(average_order_value)],
    ["Total Units Ordered", f"{total_units:,}"],
]

story.append(create_table(kpi_data, [250, 230]))
story.append(Spacer(1, 20))
story.append(Paragraph(
    "This section presents the overall business performance using "
    "customer, order, product and payment data.",
    styles["ReportBody"],
))
story.append(PageBreak())

# PAGE 3: SALES ANALYSIS
story.append(Paragraph("2. Sales Performance", styles["SectionHeading"]))
story.append(Paragraph(
    "The chart below shows monthly revenue from successful paid payments.",
    styles["ReportBody"],
))
story.append(Image(monthly_chart, width=7 * inch, height=3.1 * inch))

monthly_table = [["Month", "Revenue", "Growth"]]

for _, row in monthly_revenue.iterrows():
    growth = (
        f"{row['growth']:.2f}%"
        if pd.notna(row["growth"])
        else "N/A"
    )

    monthly_table.append([
        row["month"],
        money(row["amount"]),
        growth,
    ])

story.append(create_table(monthly_table, [150, 180, 150]))
story.append(PageBreak())

# PAGE 4: PRODUCT ANALYSIS
story.append(Paragraph("3. Product and Category Analysis", styles["SectionHeading"]))
story.append(Image(category_chart, width=6.5 * inch, height=3.0 * inch))
story.append(Spacer(1, 10))
story.append(Image(product_chart, width=6.5 * inch, height=3.0 * inch))

product_table = [["Product", "Quantity Sold", "Revenue"]]

for _, row in top_products.iterrows():
    product_table.append([
        row["product_name"],
        int(row["quantity_sold"]),
        money(row["revenue"]),
    ])

story.append(Spacer(1, 10))
story.append(create_table(product_table, [190, 120, 170]))
story.append(PageBreak())

# PAGE 5: CUSTOMER ANALYSIS
story.append(Paragraph("4. Customer Analytics", styles["SectionHeading"]))
story.append(Image(customer_chart, width=5 * inch, height=3.0 * inch))

customer_type_table = [
    ["Customer Type", "Number of Customers"],
    ["One-time Purchasers", f"{one_time:,}"],
    ["Returning Customers", f"{returning:,}"],
]

story.append(create_table(customer_type_table, [250, 230]))
story.append(Spacer(1, 20))

story.append(Paragraph(
    "Top 5 Customers by Paid Spending",
    styles["Heading2"],
))

top_customer_table = [["Customer", "Paid Spending", "Paid Orders"]]

for _, row in top_customers.iterrows():
    top_customer_table.append([
        row["customer_name"],
        money(row["total_spent"]),
        int(row["order_count"]),
    ])

story.append(create_table(top_customer_table, [190, 150, 140]))
story.append(PageBreak())

# PAGE 6: OPERATIONS AND INVENTORY
story.append(Paragraph(
    "5. Orders, Payments and Inventory",
    styles["SectionHeading"],
))

story.append(Paragraph("Order Status", styles["Heading2"]))

status_table = [["Order Status", "Number of Orders"]]

for _, row in order_status.iterrows():
    status_table.append([row["status"].title(), int(row["count"])])

story.append(create_table(status_table, [250, 230]))
story.append(Spacer(1, 20))

story.append(Paragraph("Paid Revenue by Payment Method", styles["Heading2"]))

payment_table = [["Payment Method", "Paid Revenue"]]

for _, row in payment_methods.iterrows():
    payment_table.append([
        str(row["payment_method"]),
        money(row["amount"]),
    ])

story.append(create_table(payment_table, [250, 230]))
story.append(Spacer(1, 20))

story.append(Paragraph("Low Stock Products (50 Units or Less)", styles["Heading2"]))

stock_table = [["Product", "Category", "Available Stock"]]

for _, row in low_stock.iterrows():
    stock_table.append([
        row["product_name"],
        row["category"],
        int(row["stock"]),
    ])

story.append(create_table(stock_table, [180, 160, 140]))
story.append(PageBreak())

# PAGE 7: INSIGHTS AND RECOMMENDATIONS
story.append(Paragraph(
    "6. Business Insights and Recommendations",
    styles["SectionHeading"],
))

for index, insight in enumerate(insights, start=1):
    story.append(Paragraph(
        f"<b>{index}.</b> {insight}",
        styles["ReportBody"],
    ))

story.append(Spacer(1, 20))

story.append(Paragraph(
    "Recommendations",
    styles["Heading2"],
))

recommendations = [
    "Study high-performing months to identify seasonal sales opportunities.",
    "Promote high-revenue product categories through targeted campaigns.",
    "Encourage one-time purchasers to make repeat purchases through offers.",
    "Monitor inventory levels and replenish products with low stock.",
    "Continue tracking customer spending and purchase frequency.",
]

for index, recommendation in enumerate(recommendations, start=1):
    story.append(Paragraph(
        f"<b>{index}.</b> {recommendation}",
        styles["ReportBody"],
    ))

story.append(Spacer(1, 25))
story.append(Paragraph(
    "End of Business Analytics Report",
    styles["CoverSubtitle"],
))

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

def add_footer(canvas, document):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)

    canvas.drawString(
        40,
        25,
        "E-Commerce Business Analytics Report",
    )

    canvas.drawRightString(
        A4[0] - 40,
        25,
        f"Page {document.page}",
    )

    canvas.restoreState()


# --------------------------------------------------
# GENERATE PDF
# --------------------------------------------------

doc.build(
    story,
    onFirstPage=add_footer,
    onLaterPages=add_footer,
)

print("\n========================================")
print("PDF REPORT GENERATED SUCCESSFULLY!")
print("========================================")
print(f"Report location: {PDF_PATH}")
print("========================================")