# Recreating This Dashboard in Power BI

Step-by-step guide to rebuild the Sales Performance Dashboard in Power BI Desktop
from `data/cleaned_sales_data.csv`.

> **Note:** The dataset is synthetic sample data created for learning/portfolio
> practice. It is not real company data.

## 1. Load the data

1. Open **Power BI Desktop** → **Get data** → **Text/CSV**.
2. Choose `data/cleaned_sales_data.csv` → **Transform Data** (opens Power Query).
3. Check column types:
   - `Order_Date` → Date
   - `Quantity` → Whole Number
   - `Unit_Price_INR`, `Sales_Amount_INR`, `Profit_INR` → Decimal Number
   - `Discount`, `Profit_Margin` → Decimal Number (format as % later)
   - Text columns (`Region`, `Category`, `Product`, etc.) → Text
4. Rename the query to **Sales**, then **Close & Apply**.

## 2. Add a Date table (data model)

A separate date table makes time-intelligence DAX (MoM, YTD) work correctly.

1. **Modeling** tab → **New table**, paste:

   ```DAX
   Date =
   CALENDAR ( DATE ( 2025, 1, 1 ), DATE ( 2025, 12, 31 ) )
   ```

2. Add calculated columns to the Date table:

   ```DAX
   Year = YEAR ( 'Date'[Date] )
   Month Number = MONTH ( 'Date'[Date] )
   Month Name = FORMAT ( 'Date'[Date], "mmm yyyy" )
   Quarter = "Q" & QUARTER ( 'Date'[Date] )
   ```

3. Sort **Month Name** by **Month Number** (Column tools → Sort by column),
   so months appear Jan → Dec instead of alphabetically.
4. In **Model view**, drag `Date[Date]` onto `Sales[Order_Date]` to create a
   one-to-many relationship. Mark the Date table as a date table
   (Table tools → Mark as date table → `Date` column).

## 3. Create the DAX measures

Create a measures table first (optional but tidy): **Enter data** → name it
`_Measures`, load it, then add each measure below with **New measure**.

```DAX
Total Revenue = SUM ( Sales[Sales_Amount_INR] )

Total Profit = SUM ( Sales[Profit_INR] )

Total Orders = COUNTROWS ( Sales )

Unique Customers = DISTINCTCOUNT ( Sales[Customer_ID] )

Average Order Value = DIVIDE ( [Total Revenue], [Total Orders] )

Profit Margin % = DIVIDE ( [Total Profit], [Total Revenue] )

Units Sold = SUM ( Sales[Quantity] )

Revenue Previous Month =
CALCULATE ( [Total Revenue], DATEADD ( 'Date'[Date], -1, MONTH ) )

Revenue MoM % =
DIVIDE ( [Total Revenue] - [Revenue Previous Month], [Revenue Previous Month] )

Revenue YTD =
TOTALYTD ( [Total Revenue], 'Date'[Date] )
```

Format `Total Revenue`, `Total Profit`, `Average Order Value` as currency (₹),
and `Profit Margin %`, `Revenue MoM %` as percentages.

### Measure vs calculated column (interview point)

- A **measure** is calculated at query time based on the current filter context
  (slicers, chart selections) — e.g. `Total Revenue` changes when you pick a region.
- A **calculated column** is computed row by row when data is refreshed and stored
  in the model — e.g. `Profit_Margin` per order. Use columns for row-level values
  you want to slice/filter by, measures for aggregations.

## 4. Build the dashboard page

Set the page size to 16:9. Add visuals in this order:

### KPI cards (top row)
Five **Card** visuals, one each for:
`Total Revenue`, `Total Profit`, `Total Orders`, `Average Order Value`, `Profit Margin %`.

Expected values on the full (unfiltered) data:
₹2.93 Cr revenue, ₹43.45 lakh profit, 1,200 orders, ₹24,378 AOV, 14.85% margin.

### Charts
1. **Line chart — Monthly Revenue Trend**
   - X-axis: `Date[Month Name]` (sorted by Month Number)
   - Y-axis: `Total Revenue`
   - Optional second line: `Total Profit`
2. **Clustered column chart — Revenue by Region**
   - X-axis: `Sales[Region]`, Y-axis: `Total Revenue`
   - Turn on data labels.
3. **Bar chart — Revenue by Category**
   - Y-axis: `Sales[Category]`, X-axis: `Total Revenue`, sorted descending.
4. **Donut chart — Revenue by Sales Channel**
   - Legend: `Sales[Sales_Channel]`, Values: `Total Revenue`
5. **Table — Top 10 Products**
   - Columns: `Product`, `Category`, `Total Orders`, `Total Revenue`, `Total Profit`, `Profit Margin %`
   - Visual-level filter: Top N = 10 by `Total Revenue`.

### Slicers (left side or top)
Add slicers for:
- `Date[Month Name]` (or a date range slicer on `Date[Date]`)
- `Sales[Region]`
- `Sales[Category]`
- `Sales[Customer_Segment]`
- `Sales[Sales_Channel]`

Check that every KPI card and chart updates when you change a slicer — that is
the whole point of measures + relationships.

## 5. Formatting tips

- Use one accent colour (e.g. navy `#1F3864` + blue `#2E75B6`) across titles/cards.
- Add a title text box: “Sales Performance Dashboard — 2025 (Sample Data)”.
- Format revenue axes in lakhs/crores (Format → Display units) so labels stay short.
- Add data labels only where they help (region/category bars), not on the line chart.

## 6. Publish / share (optional)

- **File → Save** as `Sales_Performance_Dashboard.pbix` in this `powerbi/` folder.
- If you have a Power BI Service account, **Publish** to share a link; otherwise
  export a screenshot/PDF for your portfolio (compare with
  `dashboard/sales_dashboard.png` in this project).

## 7. Things to try next

- Drill-through page: right-click a region → drill through to city-level detail.
- Conditional formatting on the Top Products table (colour scale on Profit Margin %).
- A second page for customer analysis: repeat vs one-time customers, top customers.
