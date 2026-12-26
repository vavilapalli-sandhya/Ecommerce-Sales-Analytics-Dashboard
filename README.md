# 🛒 E-Commerce Sales & Customer Analytics

A professional Business Intelligence and Data Analytics project built using Python, SQL, Pandas, and Streamlit to analyze e-commerce sales performance, customer behavior, product performance, and business operations.

The project transforms raw e-commerce data into meaningful business insights through an interactive dashboard and an automatically generated PDF business report.

## 🌐 Live Dashboard

**Explore the live interactive dashboard here:**

[Open E-Commerce Sales & Customer Analytics Dashboard](https://ecommerce-sales-analytics-dashboard-wyu7ypkcacuk6whrzszfmu.streamlit.app/)

---

## 📌 Project Overview

The E-Commerce Sales & Customer Analytics project helps businesses understand their sales performance, identify valuable customers, analyze product trends, and monitor inventory.

It includes an interactive dashboard with multiple visualizations, business KPIs, analytical reports, and downloadable datasets.

## ✨ Key Features

### 1. Business KPI Analysis
- Total customers
- Total orders
- Total products
- Total paid revenue
- Number of paid orders
- Total products ordered

### 2. Sales Analytics
- Monthly revenue analysis
- Month-over-month revenue growth
- Best and lowest revenue months
- Category-wise revenue analysis

### 3. Customer Analytics
- One-time and returning customer analysis
- Top 10 customers by spending
- RFM customer segmentation
- Customer purchasing behavior

### 4. Product Analytics
- Top-selling products
- Lowest-selling products
- Category-wise product performance
- Product quantity analysis

### 5. Order and Payment Analytics
- Order status distribution
- Payment method analysis
- Payment status monitoring

### 6. Inventory Analytics
- Product stock analysis
- Low-stock product identification
- Inventory monitoring

### 7. Interactive Dashboard
- Interactive Plotly charts
- City and order status filters
- Date-based filtering
- Reset filters option
- Database explorer

### 8. Business Reports and Exports
- Downloadable CSV datasets
- Automatically generated PDF business analytics report
- Business insights and recommendations

---

## 📸 Dashboard Preview

![Dashboard Overview](screenshots/dashboard_overview.jpeg)

![Sales Analytics](screenshots/sales_analytics.jpeg)

![Product Analytics](screenshots/product_analytics.jpeg)

![Customer Analytics](screenshots/customer_analytics.jpeg)

![Customer RFM](screenshots/customer_rfm.jpeg)
---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| SQLite | Database management |
| SQL | Data querying and analysis |
| Pandas | Data manipulation and analysis |
| NumPy | Numerical operations |
| Streamlit | Interactive dashboard |
| Plotly | Interactive data visualization |
| Matplotlib | Report chart generation |
| ReportLab | PDF report generation |

---

## 📂 Project Structure

```text
Ecommerce_Sales_Analytics/
│
├── data/
│   └── ecommerce.db
│
├── sql/
│   ├── schema.sql
│   └── analysis_queries.sql
│
├── src/
│   ├── database.py
│   ├── analysis.py
│   └── generate_data.py
│
├── visualizations/
│
├── reports/
│   ├── Ecommerce_Business_Analytics_Report.pdf
│   └── charts/
│
├── screenshots/
│   ├── dashboard_overview.png
│   ├── sales_analytics.png
│   ├── product_analytics.png
│   ├── customer_analytics.png
│   └── customer_rfm.png
│
├── dashboard.py
├── dashboard_backup.py
├── generate_report.py
├── main.py
├── requirements.txt
└── README.md
```

---

## 📊 Key Business Metrics

The project analyzes an e-commerce dataset containing:

| Metric | Value |
|---|---:|
| Total Customers | 500 |
| Total Orders | 1,000 |
| Total Products | 23 |
| Total Paid Revenue | ₹84,128,640 |
| Paid Orders | 823 |
| Total Product Units Ordered | 4,004 |

*These values represent the current sample database and may change if the data is updated.*

---

## ⚙️ Installation and Setup

### Step 1: Clone the Repository

Replace `YOUR_GITHUB_USERNAME` and `YOUR_REPOSITORY_NAME` with your actual GitHub details.

```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/YOUR_REPOSITORY_NAME.git
```

### Step 2: Navigate to the Project Folder

```bash
cd Ecommerce_Sales_Analytics
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate
```

### Step 5: Install Required Packages

```bash
pip install -r requirements.txt
```

### Step 6: Run the Streamlit Dashboard

```bash
python -m streamlit run dashboard.py
```

The interactive dashboard will open in your browser.

---

## 📄 Generate Business Analytics Report

To generate the professional PDF business report, run:

```bash
python generate_report.py
```

The generated report will be saved inside:

```text
reports/Ecommerce_Business_Analytics_Report.pdf
```

The report includes:
- Business KPIs
- Monthly revenue analysis
- Product and category performance
- Customer analytics
- Order and payment analysis
- Inventory analysis
- Business insights and recommendations

---

## 💡 Business Value

This project demonstrates how data analytics can help e-commerce businesses:

- Monitor overall business performance.
- Identify revenue trends and growth patterns.
- Understand customer purchasing behavior.
- Identify high-value and returning customers.
- Discover top-performing products.
- Monitor inventory levels.
- Make data-driven business decisions.

---

## 🚀 Future Improvements

- Sales forecasting using Machine Learning.
- Customer churn prediction.
- Advanced customer segmentation.
- Product recommendation system.
- Real-time sales analytics.
- Cloud database integration.

---

## 👩‍💻 Author

**Sandhya Vavilapalli**

B.Tech – Computer Science and Engineering  
Andhra University College of Engineering

**Areas of Interest:** Software Development, Data Analytics, Artificial Intelligence and Machine Learning.

---

⭐ If you find this project interesting, feel free to explore the repository!