
import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="E-Commerce Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)


# =====================================================
# 2. DATABASE
# =====================================================

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "ecommerce.db"


@st.cache_data
def load_table(table_name):

    conn = sqlite3.connect(DB_PATH)

    try:
        df = pd.read_sql_query(
            f"SELECT * FROM {table_name}",
            conn
        )
    finally:
        conn.close()

    return df


customers = load_table("customers")
products = load_table("products")
orders = load_table("orders")
order_details = load_table("order_details")
payments = load_table("payments")


# =====================================================
# 3. DATA PREPARATION
# =====================================================

if "city" not in orders.columns:

    orders = orders.merge(
        customers[["customer_id", "city"]],
        on="customer_id",
        how="left"
    )

orders["order_date"] = pd.to_datetime(
    orders["order_date"],
    errors="coerce"
)

sales_details = order_details.merge(
    products,
    on="product_id",
    how="left"
)

sales_details = sales_details.merge(
    orders[
        ["order_id", "order_date", "status", "customer_id", "city"]
    ],
    on="order_id",
    how="left"
)


# =====================================================
# 4. CUSTOM CSS
# =====================================================

st.markdown(
    """
    <style>

    /* MAIN BACKGROUND */

    .stApp {
        background-color: #0B1120 !important;
        color: white !important;
    }

    /* SIDEBAR */

    section[data-testid="stSidebar"] {
        background-color: #111B2E !important;
    }

    section[data-testid="stSidebar"] * {
        color: #FFFFFF !important;
    }

    /* HEADINGS */

    h1, h2, h3, h4 {
        color: #FFFFFF !important;
    }

    /* KPI CARDS */

    [data-testid="stMetric"] {
        background: #172338 !important;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #263750;
    }

    [data-testid="stMetricLabel"] {
        color: #94A3B8 !important;
    }

    [data-testid="stMetricValue"] {
        color: #38BDF8 !important;
    }


    /* =========================================
       CITY AND ORDER STATUS MULTISELECT TAGS
       ========================================= */

    /* Force selected tags to cyan */

    [data-baseweb="tag"],
    span[data-baseweb="tag"],
    div[data-baseweb="tag"] {
        background-color: #075985 !important;
        border: 1px solid #22D3EE !important;
        color: #FFFFFF !important;
        border-radius: 7px !important;
    }

    /* Text inside selected tags */

    [data-baseweb="tag"] *,
    span[data-baseweb="tag"] *,
    div[data-baseweb="tag"] * {
        color: #FFFFFF !important;
        fill: #FFFFFF !important;
    }

    /* Remove button inside tags */

    [data-baseweb="tag"] svg {
        fill: #FFFFFF !important;
        color: #FFFFFF !important;
    }

    /* Multiselect input background */

    div[data-testid="stMultiSelect"] div[data-baseweb="select"] > div {
        background-color: #172338 !important;
        border: 1px solid #22D3EE !important;
    }

    /* Dropdown menu */

    div[data-baseweb="popover"] {
        background-color: #172338 !important;
    }

    ul[role="listbox"] {
        background-color: #172338 !important;
    }

    li[role="option"] {
        background-color: #172338 !important;
        color: white !important;
    }

    li[role="option"]:hover {
        background-color: #075985 !important;
        color: white !important;
    }


    /* =========================================
       DATE INPUT
       ========================================= */

    /* Date input box */

    div[data-testid="stDateInput"] input {
        background-color: #172338 !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        border: 1px solid #22D3EE !important;
        border-radius: 8px !important;
    }

    /* Calendar icon */

    div[data-testid="stDateInput"] button {
        background-color: #172338 !important;
        color: #FFFFFF !important;
    }

    div[data-testid="stDateInput"] svg {
        color: #FFFFFF !important;
        fill: #FFFFFF !important;
    }

    /* Calendar popup */

    div[data-baseweb="calendar"] {
        background-color: #172338 !important;
        color: #FFFFFF !important;
    }

    div[data-baseweb="calendar"] * {
        color: #FFFFFF !important;
    }

    /* Calendar days */

    div[data-baseweb="calendar"] button {
        background-color: #172338 !important;
        color: #FFFFFF !important;
        border-radius: 6px !important;
    }

    /* Hover date */

    div[data-baseweb="calendar"] button:hover {
        background-color: #075985 !important;
    }

    /* Selected date */

    div[data-baseweb="calendar"] button[aria-selected="true"] {
        background-color: #0891B2 !important;
        color: #FFFFFF !important;
    }


    /* =========================================
       OTHER INPUTS
       ========================================= */

    input, textarea {
        background-color: #172338 !important;
        color: #FFFFFF !important;
    }

    /* BUTTONS */

    div.stButton > button {
        background-color: #075985 !important;
        color: white !important;
        border: 1px solid #22D3EE !important;
        border-radius: 8px !important;
    }

    div.stButton > button:hover {
        background-color: #0891B2 !important;
    }

    div.stDownloadButton > button {
        background-color: #075985 !important;
        color: white !important;
        border: 1px solid #22D3EE !important;
    }

    /* DIVIDER */

    hr {
        border-color: #263750 !important;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# =====================================================
# 5. HEADER
# =====================================================

st.title("📊 E-Commerce Sales & Customer Analytics")

st.markdown(
    """
    <p style="font-size:17px; margin-top:10px;">
        Discover sales trends, understand customers
        and explore business performance.
    </p>

    <span style="
        background:#075985;
        padding:7px 14px;
        border-radius:20px;
        font-size:13px;
        color:white;
        border:1px solid #22D3EE;
    ">
        ✨ BUSINESS INTELLIGENCE DASHBOARD
    </span>
    """,
    unsafe_allow_html=True
)

st.markdown("---")


# =====================================================
# 6. SIDEBAR FILTERS
# =====================================================

st.sidebar.title("🎛️ Dashboard Filters")

st.sidebar.caption(
    "Customize your dashboard using the filters below."
)

city_options = sorted(
    orders["city"].dropna().unique().tolist()
)

status_options = sorted(
    orders["status"].dropna().unique().tolist()
)

min_date = orders["order_date"].min().date()
max_date = orders["order_date"].max().date()


# RESET BEFORE WIDGET CREATION

if st.session_state.pop("reset_filters", False):

    st.session_state["city_filter"] = city_options

    st.session_state["status_filter"] = status_options

    st.session_state["date_filter"] = (
        min_date,
        max_date
    )


# CITY FILTER

selected_cities = st.sidebar.multiselect(
    "🏙️ Select City",
    options=city_options,
    default=city_options,
    key="city_filter"
)


# ORDER STATUS FILTER

selected_status = st.sidebar.multiselect(
    "📦 Select Order Status",
    options=status_options,
    default=status_options,
    key="status_filter"
)


# DATE FILTER

date_range = st.sidebar.date_input(
    "📅 Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
    key="date_filter"
)


# RESET BUTTON

if st.sidebar.button(
    "🔄 Reset Filters",
    use_container_width=True
):

    st.session_state["reset_filters"] = True

    st.rerun()


# =====================================================
# 7. FILTER DATA
# =====================================================

filtered_orders = orders.copy()

if selected_cities:

    filtered_orders = filtered_orders[
        filtered_orders["city"].isin(selected_cities)
    ]

else:

    filtered_orders = filtered_orders.iloc[0:0]


if selected_status:

    filtered_orders = filtered_orders[
        filtered_orders["status"].isin(selected_status)
    ]

else:

    filtered_orders = filtered_orders.iloc[0:0]


if isinstance(date_range, (tuple, list)) and len(date_range) == 2:

    start_date, end_date = date_range

    filtered_orders = filtered_orders[
        (filtered_orders["order_date"].dt.date >= start_date)
        &
        (filtered_orders["order_date"].dt.date <= end_date)
    ]


filtered_order_ids = filtered_orders["order_id"].tolist()

filtered_details = sales_details[
    sales_details["order_id"].isin(filtered_order_ids)
].copy()

filtered_payments = payments[
    payments["order_id"].isin(filtered_order_ids)
].copy()


# =====================================================
# 8. PAYMENT DATA
# =====================================================

if "payment_status" in filtered_payments.columns:

    paid_payments = filtered_payments[
        filtered_payments["payment_status"]
        .astype(str)
        .str.lower()
        .isin(["paid", "completed", "success", "successful"])
    ].copy()

else:

    paid_payments = filtered_payments.copy()


if "amount" in paid_payments.columns:

    paid_payments["amount"] = pd.to_numeric(
        paid_payments["amount"],
        errors="coerce"
    ).fillna(0)

    total_revenue = paid_payments["amount"].sum()

    average_payment = paid_payments["amount"].mean()

else:

    total_revenue = 0
    average_payment = 0


# =====================================================
# 9. KPI CARDS
# =====================================================

total_customers = filtered_orders["customer_id"].nunique()

total_orders = filtered_orders["order_id"].nunique()

total_products_sold = (
    filtered_details["quantity"].sum()
    if "quantity" in filtered_details.columns
    else 0
)

st.subheader("📌 Business Overview")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("👥 Customers", f"{total_customers:,}")

col2.metric("🛒 Orders", f"{total_orders:,}")

col3.metric("📦 Products Sold", f"{total_products_sold:,.0f}")

col4.metric("💰 Revenue", f"₹{total_revenue:,.2f}")

col5.metric("💳 Average Payment", f"₹{average_payment:,.2f}")

st.markdown("---")


# =====================================================
# 10. CHART STYLE
# =====================================================

def style_chart(ax, title, xlabel="", ylabel=""):

    ax.set_title(
        title,
        color="white",
        fontsize=13,
        fontweight="bold",
        pad=15
    )

    ax.set_xlabel(xlabel, color="white")
    ax.set_ylabel(ylabel, color="white")

    ax.tick_params(colors="white")

    ax.set_facecolor("#172338")
    ax.figure.set_facecolor("#172338")

    ax.grid(alpha=0.15, color="white")

    for spine in ax.spines.values():
        spine.set_color("#263750")


# =====================================================
# 11. MONTHLY REVENUE
# =====================================================

st.subheader("📈 Monthly Revenue Trend")

monthly_data = filtered_orders[
    ["order_id", "order_date"]
].merge(
    paid_payments[["order_id", "amount"]],
    on="order_id",
    how="inner"
)

if not monthly_data.empty:

    monthly_data["month"] = (
        monthly_data["order_date"].dt.to_period("M")
    )

    monthly_revenue = (
        monthly_data.groupby("month")["amount"]
        .sum()
        .reset_index()
    )

    monthly_revenue["month"] = monthly_revenue["month"].astype(str)

    fig, ax = plt.subplots(figsize=(12, 4))

    ax.plot(
        monthly_revenue["month"],
        monthly_revenue["amount"],
        marker="o",
        linewidth=2.5
    )

    style_chart(
        ax,
        "Monthly Revenue",
        "Month",
        "Revenue (₹)"
    )

    plt.xticks(rotation=45)
    plt.tight_layout()

    st.pyplot(fig)
    plt.close(fig)

else:

    st.info("No revenue data available for selected filters.")


st.markdown("---")


# =====================================================
# 12. CATEGORY REVENUE
# =====================================================

col1, col2 = st.columns(2)

with col1:

    st.subheader("🏷️ Revenue by Category")

    if (
        not filtered_details.empty
        and "category" in filtered_details.columns
        and "quantity" in filtered_details.columns
        and "price" in filtered_details.columns
    ):

        category_data = filtered_details.copy()

        category_data["estimated_revenue"] = (
            pd.to_numeric(category_data["quantity"], errors="coerce").fillna(0)
            *
            pd.to_numeric(category_data["price"], errors="coerce").fillna(0)
        )

        category_revenue = (
            category_data.groupby("category")["estimated_revenue"]
            .sum()
            .sort_values(ascending=False)
        )

        fig, ax = plt.subplots(figsize=(7, 5))

        category_revenue.plot(kind="bar", ax=ax)

        style_chart(
            ax,
            "Revenue by Category",
            "Category",
            "Revenue (₹)"
        )

        plt.xticks(rotation=35)
        plt.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

    else:

        st.info("Category revenue data is unavailable.")


# =====================================================
# 13. TOP SELLING PRODUCTS
# =====================================================

with col2:

    st.subheader("🏆 Top Selling Products")

    if not filtered_details.empty:

        top_products = (
            filtered_details.groupby("product_name")["quantity"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
        )

        fig, ax = plt.subplots(figsize=(7, 5))

        top_products.sort_values().plot(
            kind="barh",
            ax=ax
        )

        style_chart(
            ax,
            "Top 10 Products",
            "Quantity Sold",
            "Product"
        )

        plt.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

    else:

        st.info("No product data available.")


st.markdown("---")


# =====================================================
# 14. PAYMENT METHOD
# =====================================================

col1, col2 = st.columns(2)

with col1:

    st.subheader("💳 Payment Method Distribution")

    if "payment_method" in paid_payments.columns:

        payment_methods = paid_payments["payment_method"].value_counts()

        if not payment_methods.empty:

            fig, ax = plt.subplots(figsize=(6, 5))

            payment_methods.plot(
                kind="pie",
                autopct="%1.1f%%",
                startangle=90,
                ax=ax
            )

            ax.set_ylabel("")
            ax.set_title("Payment Methods", color="white")

            fig.set_facecolor("#172338")

            plt.tight_layout()

            st.pyplot(fig)
            plt.close(fig)

        else:

            st.info("No payment data available.")


# =====================================================
# 15. ORDER STATUS
# =====================================================

with col2:

    st.subheader("📦 Order Status Distribution")

    if not filtered_orders.empty:

        status_counts = filtered_orders["status"].value_counts()

        fig, ax = plt.subplots(figsize=(6, 5))

        status_counts.plot(kind="bar", ax=ax)

        style_chart(
            ax,
            "Order Status",
            "Status",
            "Number of Orders"
        )

        plt.xticks(rotation=30)
        plt.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

    else:

        st.info("No order status data available.")


st.markdown("---")


# =====================================================
# 16. CUSTOMERS BY CITY
# =====================================================

st.subheader("🏙️ Customers by City")

if not filtered_orders.empty:

    city_customers = (
        filtered_orders.groupby("city")["customer_id"]
        .nunique()
        .sort_values(ascending=False)
    )

    fig, ax = plt.subplots(figsize=(10, 4))

    city_customers.plot(kind="bar", ax=ax)

    style_chart(
        ax,
        "Customers by City",
        "City",
        "Number of Customers"
    )

    plt.xticks(rotation=30)
    plt.tight_layout()

    st.pyplot(fig)
    plt.close(fig)

else:

    st.info("No customer data available.")


st.markdown("---")


# =====================================================
# 17. DATABASE EXPLORER
# =====================================================

st.subheader("🗄️ Database Explorer")

table_options = [
    "customers",
    "products",
    "orders",
    "order_details",
    "payments"
]

selected_table = st.selectbox(
    "Select a database table",
    table_options
)

table_data = load_table(selected_table)

search_text = st.text_input("🔍 Search table records")

if search_text:

    mask = table_data.astype(str).apply(
        lambda column: column.str.contains(
            search_text,
            case=False,
            na=False
        )
    ).any(axis=1)

    table_data = table_data[mask]


st.write(f"Showing {len(table_data)} records")

st.dataframe(
    table_data,
    use_container_width=True,
    hide_index=True
)

csv_data = table_data.to_csv(index=False).encode("utf-8")

st.download_button(
    "⬇️ Download CSV",
    data=csv_data,
    file_name=f"{selected_table}.csv",
    mime="text/csv",
    use_container_width=True
)


# =====================================================
# 18. FOOTER
# =====================================================

st.markdown("---")

st.markdown(
    """
    <div style="text-align:center; color:#94A3B8; padding:15px;">
        <p>📊 E-Commerce Sales & Customer Analytics Dashboard</p>
        <p>Built with Python, Pandas, SQLite, Matplotlib and Streamlit</p>
    </div>
    """,
    unsafe_allow_html=True
)
