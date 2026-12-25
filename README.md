# E-Commerce Sales & Customer Analytics

## Project Overview
E-Commerce Sales & Customer Analytics is a data analytics project built using Python, SQL, and SQLite. It analyses simulated e-commerce data to identify sales trends, customer behaviour, product performance, and revenue distribution.

## Objectives
- Analyse overall sales and revenue.
- Identify top-selling products.
- Compare revenue across product categories.
- Understand customer purchasing patterns.
- Analyse payment methods and order statuses.
- Generate meaningful visualizations for business insights.

## Technologies Used
- Python
- SQL
- SQLite
- Pandas
- NumPy
- Matplotlib
- Seaborn

## Database Structure
The project uses an SQLite database containing five tables:

1. Customers
2. Products
3. Orders
4. Order Details
5. Payments

## Key Features
- Generated a sample dataset containing 500 customers and 1,000 orders.
- Designed a relational database with primary and foreign keys.
- Implemented 20 SQL queries for business analysis.
- Used Python and Pandas to retrieve and analyse database records.
- Generated five visualizations:
  - Monthly Revenue Trend
  - Revenue by Product Category
  - Top 5 Selling Products
  - Payment Method Distribution
  - Order Status Distribution

## Project Structure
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
├── main.py
├── requirements.txt
└── README.md
```

## How to Run

1. Clone the repository.
2. Install the required packages:

```bash
pip install -r requirements.txt
```

3. Generate the sample dataset:

```bash
python src/generate_data.py
```

4. Run the analysis:

```bash
python src/analysis.py
```

5. Generate visualizations:

```bash
python main.py
```

## Learning Outcomes
- Relational database design
- SQL joins, aggregation, subqueries, and window functions
- Python database connectivity
- Data cleaning and analysis using Pandas
- Data visualization using Matplotlib and Seaborn

## Note
This project uses simulated e-commerce data generated for educational and analytical purposes.

## Author
Sandhya Vavilapalli