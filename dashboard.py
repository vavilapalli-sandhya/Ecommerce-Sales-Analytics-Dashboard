import sqlite3
from pathlib import Path
import subprocess
import sys
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="E-Commerce Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "ecommerce.db"


# =========================================================
# 2. PROFESSIONAL THEME
# =========================================================

BG = "#0B1120"
CARD = "#172338"
CYAN = "#38BDF8"
PURPLE = "#A78BFA"
GREEN = "#34D399"
PINK = "#F472B6"
ORANGE = "#FBBF24"
TEXT = "#F1F5F9"
MUTED = "#94A3B8"

COLORS = [
    CYAN,
    PURPLE,
    GREEN,
    PINK,
    ORANGE,
    "#818CF8",
    "#2DD4BF",
    "#FB7185"
]

st.markdown("""
<style>

.stApp {
    background-color: #0B1120;
    color: #F1F5F9;
}

[data-testid="stSidebar"] {
    background-color: #111B2E;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

h1, h2, h3 {
    color: #F1F5F9;
}

p, label {
    color: #CBD5E1;
}

div[data-testid="stMetric"] {
    background-color: #172338;
    border: 1px solid #263650;
    padding: 20px;
    border-radius: 12px;
}

div[data-testid="stMetricLabel"] {
    color: #94A3B8;
}

div[data-testid="stMetricValue"] {
    color: #38BDF8;
}

.stButton button {
    background-color: #0891B2;
    color: white;
    border-radius: 8px;
    border: none;
}

.stButton button:hover {
    background-color: #0E7490;
    color: white;
}

hr {
    border-color: #263650;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. LOAD DATABASE
# =========================================================

@st.cache_data
def load_data():

    conn = sqlite3.connect(DB_PATH)

    customers = pd.read_sql_query(
        "SELECT * FROM customers", conn
    )

    products = pd.read_sql_query(
        "SELECT * FROM products", conn
    )

    orders = pd.read_sql_query(
        "SELECT * FROM orders", conn
    )

    order_details = pd.read_sql_query(
        "SELECT * FROM order_details", conn
    )

    payments = pd.read_sql_query(
        "SELECT * FROM payments", conn
    )

    conn.close()

    return customers, products, orders, order_details, payments


try:

    customers, products, orders, order_details, payments = load_data()

except Exception as error:

    st.error(f"Database loading failed: {error}")
    st.stop()


# =========================================================
# 4. DATA CLEANING
# =========================================================

orders["order_date"] = pd.to_datetime(
    orders["order_date"], errors="coerce"
)

payments["payment_date"] = pd.to_datetime(
    payments["payment_date"], errors="coerce"
)

orders["status"] = orders["status"].astype(str).str.strip()

payments["payment_status"] = (
    payments["payment_status"]
    .astype(str)
    .str.strip()
    .str.lower()
)

payments["amount"] = pd.to_numeric(
    payments["amount"], errors="coerce"
).fillna(0)

order_details["quantity"] = pd.to_numeric(
    order_details["quantity"], errors="coerce"
).fillna(0)

order_details["unit_price"] = pd.to_numeric(
    order_details["unit_price"], errors="coerce"
).fillna(0)

orders = orders.merge(
    customers[["customer_id", "customer_name", "city"]],
    on="customer_id",
    how="left"
)

if orders.empty:
    st.warning("No order data available.")
    st.stop()


# =========================================================
# 5. REUSABLE CHART FUNCTIONS
# =========================================================

def chart_layout(fig, height=350):

    fig.update_layout(
        height=height,
        paper_bgcolor=CARD,
        plot_bgcolor=CARD,
        font=dict(
            color=TEXT,
            family="Arial"
        ),
        margin=dict(l=20, r=20, t=45, b=30),
        legend=dict(
            font=dict(color=TEXT)
        ),
        xaxis=dict(
            gridcolor="#263650",
            zerolinecolor="#263650"
        ),
        yaxis=dict(
            gridcolor="#263650",
            zerolinecolor="#263650"
        )
    )

    return fig


def show_donut(data, names, values, title):

    if data.empty:
        st.info("No data available.")
        return

    fig = px.pie(
        data,
        names=names,
        values=values,
        hole=0.58,
        color_discrete_sequence=COLORS,
        title=title
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Value: %{value:,.0f}<br>"
            "Share: %{percent}<extra></extra>"
        )
    )

    fig.update_layout(
        showlegend=True,
        title_font_color=TEXT
    )

    st.plotly_chart(
        chart_layout(fig),
        use_container_width=True
    )


def show_bar(data, x, y, title, color=CYAN, horizontal=False):

    if data.empty:
        st.info("No data available.")
        return

    if horizontal:

        fig = px.bar(
            data,
            x=x,
            y=y,
            orientation="h",
            title=title,
            color_discrete_sequence=[color],
            text=x
        )

    else:

        fig = px.bar(
            data,
            x=x,
            y=y,
            title=title,
            color_discrete_sequence=[color],
            text=y
        )

    fig.update_traces(
        texttemplate="%{text:,.0f}",
        textposition="outside"
    )

    st.plotly_chart(
        chart_layout(fig),
        use_container_width=True
    )


# =========================================================
# 6. HEADER
# =========================================================

st.markdown(
    f"""
    <div style="
        background: linear-gradient(120deg, #172338, #1E3A5F);
        padding: 28px;
        border-radius: 15px;
        border: 1px solid #263650;
    ">
        <h1 style="color:white;">
            📊 E-Commerce Sales & Customer Analytics
        </h1>
        <p style="font-size:17px;color:#CBD5E1;">
            Discover sales trends, understand customers
            and explore business performance.
        </p>
        <span style="
            background:rgba(255,255,255,0.12);
            padding:7px 14px;
            border-radius:20px;
            font-size:13px;
            color:white;
        ">
            ✨ BUSINESS INTELLIGENCE DASHBOARD
        </span>
    </div>
    """,
    unsafe_allow_html=True
)

st.write("")


# =========================================================
# 7. SIDEBAR FILTERS
# =========================================================

st.sidebar.title("🎛️ Dashboard Filters")

min_date = orders["order_date"].min().date()
max_date = orders["order_date"].max().date()

city_options = sorted(
    orders["city"].dropna().unique().tolist()
)

status_options = sorted(
    orders["status"].dropna().unique().tolist()
)


def reset_filters():

    st.session_state["city_filter"] = city_options
    st.session_state["status_filter"] = status_options
    st.session_state["date_filter"] = (min_date, max_date)


if "city_filter" not in st.session_state:
    st.session_state["city_filter"] = city_options

if "status_filter" not in st.session_state:
    st.session_state["status_filter"] = status_options

if "date_filter" not in st.session_state:
    st.session_state["date_filter"] = (min_date, max_date)


st.sidebar.multiselect(
    "Select City",
    options=city_options,
    key="city_filter"
)

st.sidebar.multiselect(
    "Order Status",
    options=status_options,
    key="status_filter"
)

st.sidebar.date_input(
    "Select Date Range",
    min_value=min_date,
    max_value=max_date,
    key="date_filter"
)

st.sidebar.button(
    "🔄 Reset Filters",
    on_click=reset_filters,
    use_container_width=True
)


# =========================================================
# 8. APPLY FILTERS
# =========================================================

selected_cities = st.session_state["city_filter"]
selected_statuses = st.session_state["status_filter"]
selected_dates = st.session_state["date_filter"]

if len(selected_dates) == 2:

    start_date, end_date = selected_dates

elif len(selected_dates) == 1:

    start_date = end_date = selected_dates[0]

else:

    start_date, end_date = min_date, max_date


filtered_orders = orders[
    (orders["city"].isin(selected_cities)) &
    (orders["status"].isin(selected_statuses)) &
    (orders["order_date"].dt.date >= start_date) &
    (orders["order_date"].dt.date <= end_date)
].copy()

filtered_order_ids = filtered_orders["order_id"].unique()

filtered_payments = payments[
    payments["order_id"].isin(filtered_order_ids)
].copy()

paid_payments = filtered_payments[
    filtered_payments["payment_status"] == "paid"
].copy()

valid_order_ids = filtered_orders[
    filtered_orders["status"].str.lower().isin(
        ["shipped", "delivered"]
    )
]["order_id"].unique()

valid_paid_order_ids = paid_payments[
    paid_payments["order_id"].isin(valid_order_ids)
]["order_id"].unique()

sales_details = order_details[
    order_details["order_id"].isin(valid_paid_order_ids)
].copy()


# =========================================================
# 9. BUSINESS KPIs
# =========================================================

total_customers = filtered_orders["customer_id"].nunique()

total_orders = filtered_orders["order_id"].nunique()

total_products = products["product_id"].nunique()

total_revenue = paid_payments["amount"].sum()

paid_order_count = paid_payments["order_id"].nunique()

average_order_value = (
    total_revenue / paid_order_count
    if paid_order_count > 0 else 0
)

products_sold = sales_details["quantity"].sum()


st.markdown("## 📌 Business Overview")

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric(
    "👥 Customers",
    f"{total_customers:,}"
)

c2.metric(
    "📦 Total Orders",
    f"{total_orders:,}"
)

c3.metric(
    "🛍️ Products Sold",
    f"{products_sold:,.0f}"
)

c4.metric(
    "💰 Paid Revenue",
    f"₹{total_revenue:,.0f}"
)

c5.metric(
    "📈 Average Order Value",
    f"₹{average_order_value:,.0f}"
)


st.divider()


# =========================================================
# 10. MONTHLY SALES ANALYSIS
# =========================================================

st.markdown("## 📈 Sales Performance")

monthly = paid_payments.dropna(
    subset=["payment_date"]
).copy()

monthly["Month"] = (
    monthly["payment_date"].dt.to_period("M").astype(str)
)

monthly_revenue = (
    monthly.groupby("Month")
    .agg(
        Revenue=("amount", "sum"),
        Paid_Orders=("order_id", "nunique")
    )
    .reset_index()
    .sort_values("Month")
)

monthly_revenue["Growth"] = (
    monthly_revenue["Revenue"].pct_change() * 100
)

col1, col2 = st.columns(2)

with col1:

    st.markdown("### Monthly Revenue Trend")

    if not monthly_revenue.empty:

        fig = px.line(
            monthly_revenue,
            x="Month",
            y="Revenue",
            markers=True,
            title="Monthly Revenue",
            color_discrete_sequence=[CYAN]
        )

        fig.update_traces(
            line_width=3,
            hovertemplate=(
                "Month: %{x}<br>"
                "Revenue: ₹%{y:,.0f}<extra></extra>"
            )
        )

        st.plotly_chart(
            chart_layout(fig),
            use_container_width=True
        )

    else:

        st.info("No monthly revenue available.")

with col2:

    st.markdown("### Monthly Revenue Growth")

    growth_data = monthly_revenue.dropna(
        subset=["Growth"]
    )

    if not growth_data.empty:

        fig = px.bar(
            growth_data,
            x="Month",
            y="Growth",
            color="Growth",
            color_continuous_scale="RdYlGn",
            title="Month-over-Month Growth (%)",
            text="Growth"
        )

        fig.update_traces(
            texttemplate="%{text:.1f}%",
            textposition="outside"
        )

        st.plotly_chart(
            chart_layout(fig),
            use_container_width=True
        )

    else:

        st.info("Not enough monthly data to calculate growth.")


if not monthly_revenue.empty:

    best_month = monthly_revenue.loc[
        monthly_revenue["Revenue"].idxmax()
    ]

    worst_month = monthly_revenue.loc[
        monthly_revenue["Revenue"].idxmin()
    ]

    c1, c2 = st.columns(2)

    c1.success(
        f"🏆 Best Month: {best_month['Month']} | "
        f"₹{best_month['Revenue']:,.0f}"
    )

    c2.info(
        f"📉 Lowest Month: {worst_month['Month']} | "
        f"₹{worst_month['Revenue']:,.0f}"
    )


st.divider()


# =========================================================
# 11. PRODUCT AND CATEGORY ANALYSIS
# =========================================================

st.markdown("## 🛍️ Product Analytics")

product_sales = sales_details.merge(
    products[
        ["product_id", "product_name", "category"]
    ],
    on="product_id",
    how="left"
)

product_sales["Revenue"] = (
    product_sales["quantity"] *
    product_sales["unit_price"]
)

category_revenue = (
    product_sales.groupby("category")["Revenue"]
    .sum()
    .reset_index()
    .sort_values("Revenue", ascending=False)
)

col1, col2 = st.columns(2)

with col1:

    st.markdown("### Revenue by Category")

    show_donut(
        category_revenue,
        "category",
        "Revenue",
        "Category Revenue Distribution"
    )

with col2:

    st.markdown("### Top 10 Products")

    top_products = (
        product_sales.groupby("product_name")["quantity"]
        .sum()
        .reset_index()
        .sort_values("quantity", ascending=False)
        .head(10)
    )

    show_bar(
        top_products,
        "quantity",
        "product_name",
        "Top Selling Products",
        PURPLE,
        horizontal=True
    )


# =========================================================
# 12. LOWEST SELLING PRODUCTS
# =========================================================

st.markdown("### Lowest Selling Products")

bottom_products = (
    product_sales.groupby("product_name")["quantity"]
    .sum()
    .reset_index()
    .sort_values("quantity", ascending=True)
    .head(10)
)

show_bar(
    bottom_products,
    "quantity",
    "product_name",
    "Lowest Selling Products",
    PINK,
    horizontal=True
)


st.divider()


# =========================================================
# 13. CUSTOMER ANALYTICS
# =========================================================

st.markdown("## 👥 Customer Analytics")

customer_orders = filtered_orders[
    filtered_orders["order_id"].isin(
        paid_payments["order_id"].unique()
    )
].copy()

customer_orders = customer_orders.merge(
    paid_payments[
        ["order_id", "amount"]
    ],
    on="order_id",
    how="inner"
)

customer_summary = (
    customer_orders.groupby(
        ["customer_id", "customer_name"]
    )
    .agg(
        Orders=("order_id", "nunique"),
        Spending=("amount", "sum")
    )
    .reset_index()
)

if not customer_summary.empty:

    one_time = (
        customer_summary["Orders"] == 1
    ).sum()

    repeat = (
        customer_summary["Orders"] > 1
    ).sum()

    c1, c2, c3 = st.columns(3)

    c1.metric("One-time Purchasers", one_time)

    c2.metric("Repeat Purchasers", repeat)

    c3.metric(
        "Total Paying Customers",
        len(customer_summary)
    )

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("### Customer Purchase Distribution")

        customer_type = pd.DataFrame({
            "Customer Type": [
                "One-time Purchasers",
                "Repeat Purchasers"
            ],
            "Customers": [
                one_time,
                repeat
            ]
        })

        show_donut(
            customer_type,
            "Customer Type",
            "Customers",
            "Customer Purchase Types"
        )

    with col2:

        st.markdown("### Top 10 Customers")

        top_customers = customer_summary.sort_values(
            "Spending", ascending=False
        ).head(10)

        fig = px.bar(
            top_customers.sort_values("Spending"),
            x="Spending",
            y="customer_name",
            orientation="h",
            color_discrete_sequence=[GREEN],
            title="Highest Spending Customers"
        )

        fig.update_traces(
            hovertemplate=(
                "%{y}<br>"
                "Spending: ₹%{x:,.0f}<extra></extra>"
            )
        )

        st.plotly_chart(
            chart_layout(fig),
            use_container_width=True
        )

else:

    st.info("No customer purchase data available.")


# =========================================================
# 14. RFM SEGMENTATION
# =========================================================

st.markdown("### 🎯 RFM Customer Segmentation")

if not customer_orders.empty:

    rfm = customer_orders.groupby(
        "customer_id"
    ).agg(
        Frequency=("order_id", "nunique"),
        Monetary=("amount", "sum"),
        Last_Purchase=("order_date", "max")
    ).reset_index()

    reference_date = (
        customer_orders["order_date"].max()
        + pd.Timedelta(days=1)
    )

    rfm["Recency"] = (
        reference_date - rfm["Last_Purchase"]
    ).dt.days

    # Percentile-based scores work even with small datasets.

    rfm["R_Score"] = np.ceil(
        rfm["Recency"].rank(pct=True, ascending=False) * 4
    ).clip(1, 4).astype(int)

    rfm["F_Score"] = np.ceil(
        rfm["Frequency"].rank(pct=True) * 4
    ).clip(1, 4).astype(int)

    rfm["M_Score"] = np.ceil(
        rfm["Monetary"].rank(pct=True) * 4
    ).clip(1, 4).astype(int)

    rfm["RFM_Score"] = (
        rfm["R_Score"].astype(str) +
        rfm["F_Score"].astype(str) +
        rfm["M_Score"].astype(str)
    )

    def segment_customer(row):

        if row["R_Score"] >= 3 and row["F_Score"] >= 3:
            return "Champions"

        elif row["F_Score"] >= 3:
            return "Loyal Customers"

        elif row["R_Score"] >= 3:
            return "Potential Loyalists"

        elif row["R_Score"] <= 2 and row["F_Score"] >= 2:
            return "At Risk"

        else:
            return "Needs Attention"

    rfm["Segment"] = rfm.apply(
        segment_customer,
        axis=1
    )

    segment_data = (
        rfm["Segment"]
        .value_counts()
        .reset_index()
    )

    segment_data.columns = [
        "Segment",
        "Customers"
    ]

    col1, col2 = st.columns(2)

    with col1:

        show_donut(
            segment_data,
            "Segment",
            "Customers",
            "Customer Segments"
        )

    with col2:

        st.markdown("#### RFM Customer Details")

        st.dataframe(
            rfm[
                [
                    "customer_id",
                    "Recency",
                    "Frequency",
                    "Monetary",
                    "RFM_Score",
                    "Segment"
                ]
            ].sort_values(
                "Monetary",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )

else:

    st.info("Not enough data for RFM analysis.")


st.divider()


# =========================================================
# 15. ORDER AND PAYMENT ANALYSIS
# =========================================================

st.markdown("## 📦 Order & Payment Analytics")

col1, col2 = st.columns(2)

with col1:

    st.markdown("### Order Status Distribution")

    status_data = (
        filtered_orders["status"]
        .value_counts()
        .reset_index()
    )

    status_data.columns = [
        "Status",
        "Orders"
    ]

    show_donut(
        status_data,
        "Status",
        "Orders",
        "Order Status"
    )

with col2:

    st.markdown("### Payment Method Distribution")

    payment_method_data = (
        paid_payments.groupby("payment_method")["amount"]
        .sum()
        .reset_index()
        .sort_values("amount", ascending=False)
    )

    show_donut(
        payment_method_data,
        "payment_method",
        "amount",
        "Revenue by Payment Method"
    )


st.divider()


# =========================================================
# 16. CITY PERFORMANCE
# =========================================================

st.markdown("## 🌍 City Performance")

city_analysis = (
    filtered_orders.groupby("city")
    .agg(
        Total_Orders=("order_id", "nunique"),
        Customers=("customer_id", "nunique")
    )
    .reset_index()
    .sort_values("Total_Orders", ascending=False)
)

if not city_analysis.empty:

    fig = px.bar(
        city_analysis.sort_values("Total_Orders"),
        x="Total_Orders",
        y="city",
        orientation="h",
        color="Total_Orders",
        color_continuous_scale="Teal",
        title="Orders by City",
        hover_data=["Customers"]
    )

    st.plotly_chart(
        chart_layout(fig, 400),
        use_container_width=True
    )

    st.dataframe(
        city_analysis,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info("No city data available.")


st.divider()


# =========================================================
# 17. INVENTORY ANALYSIS
# =========================================================

st.markdown("## 📋 Inventory & Stock Analysis")

stock_data = products[
    ["product_name", "category", "stock"]
].copy()

stock_data["stock"] = pd.to_numeric(
    stock_data["stock"], errors="coerce"
).fillna(0)

low_stock = stock_data[
    stock_data["stock"] <= 50
].sort_values("stock")

c1, c2, c3 = st.columns(3)

c1.metric(
    "Total Products",
    len(stock_data)
)

c2.metric(
    "Low Stock Products",
    len(low_stock)
)

c3.metric(
    "Lowest Stock",
    int(stock_data["stock"].min())
)

col1, col2 = st.columns(2)

with col1:

    st.markdown("### Stock Levels")

    fig = px.bar(
        stock_data.sort_values("stock"),
        x="stock",
        y="product_name",
        orientation="h",
        color="stock",
        color_continuous_scale="RdYlGn",
        title="Product Inventory"
    )

    st.plotly_chart(
        chart_layout(fig, 450),
        use_container_width=True
    )

with col2:

    st.markdown("### Products Requiring Attention")

    if not low_stock.empty:

        st.dataframe(
            low_stock,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.success("All products have sufficient stock.")


st.divider()


# =========================================================
# 18. AUTOMATIC BUSINESS INSIGHTS
# =========================================================

st.markdown("## 💡 Business Insights")

if total_revenue > 0:

    st.success(
        f"💰 Your selected data generated "
        f"₹{total_revenue:,.0f} in paid revenue."
    )

if not category_revenue.empty:

    best_category = category_revenue.iloc[0]

    st.info(
        f"🏆 {best_category['category']} is your "
        f"highest revenue-generating category."
    )

if not top_products.empty:

    best_product = top_products.iloc[0]

    st.info(
        f"📦 {best_product['product_name']} is the "
        f"best-selling product by quantity."
    )

if not customer_summary.empty:

    best_customer = customer_summary.sort_values(
        "Spending",
        ascending=False
    ).iloc[0]

    st.success(
        f"👑 {best_customer['customer_name']} is the "
        f"highest-spending customer in the selected data."
    )

if not low_stock.empty:

    st.warning(
        f"⚠️ {len(low_stock)} products have stock levels "
        "of 50 or below. Review inventory."
    )

if paid_order_count == 0:

    st.warning("No paid orders found for the selected filters.")


st.divider()


# =========================================================
# 19. DOWNLOAD REPORTS
# =========================================================

# =========================================================
# 19. DOWNLOAD REPORTS
# =========================================================

st.markdown("## 📥 Download Reports")

c1, c2, c3 = st.columns(3)

with c1:

    st.download_button(
        "📥 Download Orders",
        data=filtered_orders.to_csv(
            index=False
        ).encode("utf-8"),
        file_name="filtered_orders.csv",
        mime="text/csv",
        use_container_width=True
    )

with c2:

    st.download_button(
        "📥 Download Products",
        data=product_sales.to_csv(
            index=False
        ).encode("utf-8"),
        file_name="product_performance.csv",
        mime="text/csv",
        use_container_width=True
    )

with c3:

    st.download_button(
        "📥 Download Customers",
        data=customer_summary.to_csv(
            index=False
        ).encode("utf-8"),
        file_name="customer_analysis.csv",
        mime="text/csv",
        use_container_width=True
    )


# ---------------------------------------------------------
# PDF BUSINESS ANALYTICS REPORT
# ---------------------------------------------------------

st.markdown("### 📄 Professional Business Analytics Report")

st.write(
    "Generate a professional PDF containing sales performance, "
    "customer analytics, product insights, inventory analysis "
    "and business recommendations."
)

if st.button(
    "✨ Generate Business Report",
    use_container_width=True
):

    with st.spinner("Generating your professional PDF report..."):

        try:

            report_script = BASE_DIR / "generate_report.py"

            result = subprocess.run(
                [sys.executable, str(report_script)],
                cwd=str(BASE_DIR),
                capture_output=True,
                text=True,
                check=True
            )

            report_path = (
                BASE_DIR /
                "reports" /
                "Ecommerce_Business_Analytics_Report.pdf"
            )

            if report_path.exists():

                st.session_state["pdf_report_ready"] = True

                st.success(
                    "Your business analytics report is ready!"
                )

            else:

                st.error("PDF file was not created.")

        except subprocess.CalledProcessError as error:

            st.error("PDF generation failed.")

            st.code(error.stderr or error.stdout)

        except Exception as error:

            st.error(f"Something went wrong: {error}")


if st.session_state.get("pdf_report_ready", False):

    report_path = (
        BASE_DIR /
        "reports" /
        "Ecommerce_Business_Analytics_Report.pdf"
    )

    if report_path.exists():

        with open(report_path, "rb") as pdf_file:

            st.download_button(
                label="⬇️ Download Professional PDF Report",
                data=pdf_file.read(),
                file_name="Ecommerce_Business_Analytics_Report.pdf",
                mime="application/pdf",
                use_container_width=True
            )

# =========================================================
# 20. DATABASE EXPLORER
# =========================================================

st.markdown("## 🗄️ Database Explorer")

table_name = st.selectbox(
    "Choose a database table",
    [
        "customers",
        "products",
        "orders",
        "order_details",
        "payments"
    ]
)

table_map = {
    "customers": customers,
    "products": products,
    "orders": orders,
    "order_details": order_details,
    "payments": payments
}

selected_table = table_map[table_name].copy()

search_text = st.text_input(
    "🔍 Search records"
)

if search_text:

    mask = selected_table.astype(str).apply(
        lambda column: column.str.contains(
            search_text,
            case=False,
            na=False
        )
    ).any(axis=1)

    selected_table = selected_table[mask]

st.caption(
    f"Showing {len(selected_table):,} records"
)

st.dataframe(
    selected_table,
    use_container_width=True,
    hide_index=True
)

st.download_button(
    "📥 Download Selected Table",
    data=selected_table.to_csv(
        index=False
    ).encode("utf-8"),
    file_name=f"{table_name}.csv",
    mime="text/csv"
)


# =========================================================
# 21. FOOTER
# =========================================================

st.markdown("---")

st.markdown(
    """
    <div style="
        text-align:center;
        color:#94A3B8;
        padding:15px;
    ">
        <h4 style="color:#38BDF8;">
            E-Commerce Sales & Customer Analytics
        </h4>
        Built with Python | SQLite | Pandas |
        Streamlit | Plotly
        <br><br>
        Business Intelligence Dashboard
    </div>
    """,
    unsafe_allow_html=True
)