-- ============================================================
-- Sales Performance Dashboard — MySQL analysis queries
-- Dataset: SYNTHETIC sample data created for learning/portfolio
-- practice (not real company data).
-- Load data/cleaned_sales_data.csv into the `sales` table, then
-- run the queries below.
-- ============================================================

CREATE DATABASE IF NOT EXISTS sales_dashboard;
USE sales_dashboard;

DROP TABLE IF EXISTS sales;
CREATE TABLE sales (
    Order_ID         VARCHAR(20)   NOT NULL,
    Order_Date       DATE          NOT NULL,
    Customer_ID      VARCHAR(20)   NOT NULL,
    Customer_Segment VARCHAR(30),
    Region           VARCHAR(30),
    City             VARCHAR(50),
    Category         VARCHAR(50),
    Product          VARCHAR(80),
    Sales_Channel    VARCHAR(30),
    Payment_Mode     VARCHAR(30),
    Quantity         INT,
    Unit_Price_INR   DECIMAL(12,2),
    Discount         DECIMAL(5,2),
    Sales_Amount_INR DECIMAL(14,2),
    Profit_INR       DECIMAL(14,2),
    Profit_Margin    DECIMAL(8,4),
    Year             INT,
    Month            VARCHAR(7),
    Month_Name       VARCHAR(12),
    PRIMARY KEY (Order_ID)
);

-- Loading notes (MySQL):
-- 1) In MySQL Workbench: right-click the `sales` table ->
--    Table Data Import Wizard -> choose cleaned_sales_data.csv.
-- 2) Or from the command line (adjust the path; enable local_infile if needed):
-- LOAD DATA LOCAL INFILE 'data/cleaned_sales_data.csv'
-- INTO TABLE sales
-- FIELDS TERMINATED BY ',' ENCLOSED BY '"'
-- LINES TERMINATED BY '\n'
-- IGNORE 1 ROWS;

-- ------------------------------------------------------------
-- 1) Headline KPIs: revenue, profit, orders, AOV, margin
-- ------------------------------------------------------------
SELECT
    COUNT(*)                                   AS total_orders,
    ROUND(SUM(Sales_Amount_INR), 2)            AS total_revenue_inr,
    ROUND(SUM(Profit_INR), 2)                  AS total_profit_inr,
    ROUND(AVG(Sales_Amount_INR), 2)            AS avg_order_value_inr,
    ROUND(SUM(Profit_INR) / SUM(Sales_Amount_INR) * 100, 2) AS profit_margin_pct,
    COUNT(DISTINCT Customer_ID)                AS unique_customers
FROM sales;

-- ------------------------------------------------------------
-- 2) Monthly revenue & profit trend
-- ------------------------------------------------------------
SELECT
    Month,
    Month_Name,
    COUNT(*)                        AS orders,
    ROUND(SUM(Sales_Amount_INR), 2) AS revenue_inr,
    ROUND(SUM(Profit_INR), 2)       AS profit_inr
FROM sales
GROUP BY Month, Month_Name
ORDER BY Month;

-- ------------------------------------------------------------
-- 3) Month-over-month revenue growth (window function)
-- ------------------------------------------------------------
WITH monthly AS (
    SELECT Month, SUM(Sales_Amount_INR) AS revenue
    FROM sales
    GROUP BY Month
)
SELECT
    Month,
    ROUND(revenue, 2) AS revenue_inr,
    ROUND(LAG(revenue) OVER (ORDER BY Month), 2) AS prev_month_revenue_inr,
    ROUND((revenue - LAG(revenue) OVER (ORDER BY Month))
          / LAG(revenue) OVER (ORDER BY Month) * 100, 2) AS mom_growth_pct
FROM monthly
ORDER BY Month;

-- ------------------------------------------------------------
-- 4) Region performance with revenue share
-- ------------------------------------------------------------
SELECT
    Region,
    COUNT(*)                        AS orders,
    ROUND(SUM(Sales_Amount_INR), 2) AS revenue_inr,
    ROUND(SUM(Profit_INR), 2)       AS profit_inr,
    ROUND(SUM(Sales_Amount_INR) / (SELECT SUM(Sales_Amount_INR) FROM sales) * 100, 2)
                                    AS revenue_share_pct,
    ROUND(SUM(Profit_INR) / SUM(Sales_Amount_INR) * 100, 2) AS profit_margin_pct
FROM sales
GROUP BY Region
ORDER BY revenue_inr DESC;

-- ------------------------------------------------------------
-- 5) Category performance
-- ------------------------------------------------------------
SELECT
    Category,
    COUNT(*)                        AS orders,
    SUM(Quantity)                   AS units_sold,
    ROUND(SUM(Sales_Amount_INR), 2) AS revenue_inr,
    ROUND(SUM(Profit_INR), 2)       AS profit_inr,
    ROUND(SUM(Profit_INR) / SUM(Sales_Amount_INR) * 100, 2) AS profit_margin_pct
FROM sales
GROUP BY Category
ORDER BY revenue_inr DESC;

-- ------------------------------------------------------------
-- 6) Top 10 products by revenue
-- ------------------------------------------------------------
SELECT
    Product,
    Category,
    COUNT(*)                        AS orders,
    SUM(Quantity)                   AS units_sold,
    ROUND(SUM(Sales_Amount_INR), 2) AS revenue_inr,
    ROUND(SUM(Profit_INR), 2)       AS profit_inr
FROM sales
GROUP BY Product, Category
ORDER BY revenue_inr DESC
LIMIT 10;

-- ------------------------------------------------------------
-- 7) Customer segment analysis
-- ------------------------------------------------------------
SELECT
    Customer_Segment,
    COUNT(*)                        AS orders,
    COUNT(DISTINCT Customer_ID)     AS customers,
    ROUND(SUM(Sales_Amount_INR), 2) AS revenue_inr,
    ROUND(AVG(Sales_Amount_INR), 2) AS avg_order_value_inr,
    ROUND(SUM(Profit_INR) / SUM(Sales_Amount_INR) * 100, 2) AS profit_margin_pct
FROM sales
GROUP BY Customer_Segment
ORDER BY revenue_inr DESC;

-- ------------------------------------------------------------
-- 8) Sales channel analysis
-- ------------------------------------------------------------
SELECT
    Sales_Channel,
    COUNT(*)                        AS orders,
    ROUND(SUM(Sales_Amount_INR), 2) AS revenue_inr,
    ROUND(SUM(Sales_Amount_INR) / (SELECT SUM(Sales_Amount_INR) FROM sales) * 100, 2)
                                    AS revenue_share_pct,
    ROUND(SUM(Profit_INR) / SUM(Sales_Amount_INR) * 100, 2) AS profit_margin_pct
FROM sales
GROUP BY Sales_Channel
ORDER BY revenue_inr DESC;

-- ------------------------------------------------------------
-- 9) Discount impact: orders, AOV and margin by discount band
-- ------------------------------------------------------------
SELECT
    CASE
        WHEN Discount = 0    THEN '0%'
        WHEN Discount <= 0.10 THEN '1-10%'
        WHEN Discount <= 0.20 THEN '11-20%'
        ELSE '21-30%'
    END                             AS discount_band,
    COUNT(*)                        AS orders,
    ROUND(AVG(Sales_Amount_INR), 2) AS avg_order_value_inr,
    ROUND(SUM(Sales_Amount_INR), 2) AS revenue_inr,
    ROUND(SUM(Profit_INR) / SUM(Sales_Amount_INR) * 100, 2) AS profit_margin_pct
FROM sales
GROUP BY discount_band
ORDER BY MIN(Discount);

-- ------------------------------------------------------------
-- 10) Top 10 customers by revenue (repeat-customer view)
-- ------------------------------------------------------------
SELECT
    Customer_ID,
    COUNT(*)                        AS orders,
    ROUND(SUM(Sales_Amount_INR), 2) AS revenue_inr,
    ROUND(SUM(Profit_INR), 2)       AS profit_inr,
    MIN(Order_Date)                 AS first_order,
    MAX(Order_Date)                 AS last_order
FROM sales
GROUP BY Customer_ID
ORDER BY revenue_inr DESC
LIMIT 10;

-- ------------------------------------------------------------
-- 11) Repeat vs one-time customers
-- ------------------------------------------------------------
WITH customer_orders AS (
    SELECT Customer_ID, COUNT(*) AS order_count, SUM(Sales_Amount_INR) AS revenue
    FROM sales
    GROUP BY Customer_ID
)
SELECT
    CASE WHEN order_count > 1 THEN 'Repeat' ELSE 'One-time' END AS customer_type,
    COUNT(*)                        AS customers,
    ROUND(SUM(revenue), 2)          AS revenue_inr,
    ROUND(AVG(revenue), 2)          AS avg_revenue_per_customer_inr
FROM customer_orders
GROUP BY customer_type;

-- ------------------------------------------------------------
-- 12) Best product in each region (window function + CTE)
-- ------------------------------------------------------------
WITH region_product AS (
    SELECT
        Region,
        Product,
        SUM(Sales_Amount_INR) AS revenue,
        RANK() OVER (PARTITION BY Region ORDER BY SUM(Sales_Amount_INR) DESC) AS rnk
    FROM sales
    GROUP BY Region, Product
)
SELECT Region, Product, ROUND(revenue, 2) AS revenue_inr
FROM region_product
WHERE rnk = 1
ORDER BY revenue_inr DESC;

-- ------------------------------------------------------------
-- 13) Loss-making orders (profit < 0) by category
-- ------------------------------------------------------------
SELECT
    Category,
    COUNT(*)                        AS loss_orders,
    ROUND(SUM(Profit_INR), 2)       AS total_loss_inr,
    ROUND(AVG(Discount) * 100, 2)   AS avg_discount_pct
FROM sales
WHERE Profit_INR < 0
GROUP BY Category
ORDER BY loss_orders DESC;

-- ------------------------------------------------------------
-- 14) City leaderboard (top 10 cities by revenue)
-- ------------------------------------------------------------
SELECT
    City,
    Region,
    COUNT(*)                        AS orders,
    ROUND(SUM(Sales_Amount_INR), 2) AS revenue_inr
FROM sales
WHERE City <> 'Unknown'
GROUP BY City, Region
ORDER BY revenue_inr DESC
LIMIT 10;
