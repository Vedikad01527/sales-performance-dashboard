# Interview Guide — Sales Performance Dashboard

Short, ready-to-say answers for explaining this project. Practice them out loud.
Be honest that the dataset is synthetic sample data created for learning — interviewers
respect that, and the skills (cleaning, SQL, Excel, Power BI) are the real point.

## 60-second project explanation

> "I built a Sales Performance Dashboard project to analyse one year of retail sales
> data across India. The dataset has 1,200 orders from 2025 with regions, categories,
> products, customer segments, and sales channels. I cleaned the raw data in Python
> using pandas — removing duplicates, fixing inconsistent casing, parsing mixed date
> formats, and handling missing values. Then I analysed it with SQL queries and built
> dashboards in Excel and Power BI with KPI cards for revenue, profit, orders, average
> order value, and profit margin. Total revenue was ₹2.93 crore with a 14.85% profit
> margin. My key finding was that Electronics brings 57% of revenue but the lowest
> margin, while higher discounts clearly reduce profit margin."

## Likely questions and short answers

**Q: What was your dataset?**
A: "A synthetic sample dataset of 1,200 orders across 2025, covering 5 regions,
15 cities, 5 product categories, 4 customer segments, and 4 sales channels. I created
it for learning, with realistic messiness like duplicates and missing values so I could
practice real data cleaning."

**Q: How did you clean the data?**
A: "In Python with pandas. I removed 18 duplicate rows, standardised casing like
'NORTH' and 'West' with extra spaces, parsed three different date formats into one,
derived 18 missing discounts from the sales amount formula, estimated 24 missing
profit values using each category's median margin, and labelled 12 missing cities as
'Unknown' instead of dropping those orders. Finally I validated that sales amount
equals quantity times unit price times one minus discount for every row."

**Q: Why estimate missing profit instead of dropping those rows?**
A: "Dropping rows would lose real orders and understate revenue. Estimating profit
from the category's median margin keeps the order count correct. It's an assumption,
so I documented it clearly in the code."

**Q: What were your key insights?**
A: "Three main ones. One, revenue is seasonal — October and November are strongest,
and second-half revenue was 38.6% higher than the first half. Two, Electronics is
57% of revenue but only 9.8% margin, while Clothing has 30% margin but small revenue,
so there's a volume-versus-margin trade-off. Three, discounts hurt profit — margin
drops from 19.5% at full price to 10.1% at 21–30% discount."

**Q: Which SQL concepts did you use?**
A: "Aggregations with GROUP BY for region, category, and segment performance;
CASE WHEN for discount bands; CTEs for monthly and customer-level analysis; and
window functions — LAG for month-over-month growth and RANK to find the best
product in each region."

**Q: Explain a JOIN you might use in this project.**
A: "If product details like cost price were in a separate products table, I'd join
sales to products on Product_ID to calculate profit per order. An INNER JOIN keeps
only matching rows; a LEFT JOIN keeps all sales rows even if a product is missing
from the master table, which helps spot data quality issues."

**Q: What DAX measures did you create in Power BI?**
A: "Total Revenue, Total Profit, Total Orders, Average Order Value using DIVIDE,
Profit Margin %, and Revenue Month-over-Month % using DATEADD with a separate
date table."

**Q: Measure vs calculated column in Power BI?**
A: "A measure is calculated at query time based on filter context, like slicers —
Total Revenue changes when you select a region. A calculated column is computed
row by row at refresh and stored in the model, like profit margin per order. I use
measures for aggregations and columns for row-level values I need to filter by."

**Q: What are slicers and why did you use them?**
A: "Slicers are visual filters — I added month, region, category, segment, and
channel slicers so a user can explore the dashboard interactively and every KPI
and chart updates together."

**Q: Why a separate date table in Power BI?**
A: "Time-intelligence functions like month-over-month and year-to-date need a
continuous date table with a relationship to the sales table. It also lets me sort
month names correctly, January to December, instead of alphabetically."

**Q: What did you do in Excel?**
A: "I built a dashboard sheet with KPI boxes, summary tables, and native Excel
charts for monthly, region, and category revenue, plus cleaned data and summary
sheets with filters, freeze panes, and currency/percentage formatting. I generated
it with a Python openpyxl script so it's reproducible."

**Q: What challenges did you face?**
A: "The mixed date formats and missing values. For dates I used pandas
to_datetime with mixed format parsing. For missing discounts, instead of assuming
zero, I derived the discount from quantity, unit price, and sales amount, which
kept the revenue formula consistent."

**Q: How would you improve this project?**
A: "Use a real or public dataset with returns data, add customer cohort retention
analysis, automate the refresh with a scheduled script, and publish the Power BI
report with drill-through pages for region-to-city analysis."

**Q: What is average order value and profit margin here?**
A: "Average order value is total revenue divided by total orders — ₹24,378.
Profit margin is total profit divided by total revenue — 14.85%."

## Numbers to remember

- 1,200 orders • ₹2.93 crore revenue • ₹43.45 lakh profit • 14.85% margin
- Average order value ₹24,378 • 417 customers • 79.4% repeat customers
- Best month: November (₹30.50 lakh) • Top region: West (26.8%)
- Top category: Electronics (57.2% revenue, 9.8% margin)
- Top product: Laptop (₹79.84 lakh) • Online channel: 46.6% of revenue
