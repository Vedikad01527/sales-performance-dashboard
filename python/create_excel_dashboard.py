"""Create the polished Excel dashboard workbook from the cleaned data.

Run from the project root (after python/sales_analysis.py):
    python3 python/create_excel_dashboard.py

Writes excel/Sales_Performance_Dashboard.xlsx with:
  Dashboard, Cleaned_Data, Monthly, Region, Category, Top_Products
"""
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
CLEANED = ROOT / "data" / "cleaned_sales_data.csv"
REPORTS = ROOT / "reports"
OUT = ROOT / "excel" / "Sales_Performance_Dashboard.xlsx"

NAVY = "1F3864"
TEAL = "2E75B6"
LIGHT = "DDEBF7"
ORANGE = "ED7D31"
WHITE = "FFFFFF"
INR = '₹#,##0'
INR2 = '₹#,##0.00'
PCT = '0.00%'

header_font = Font(name="Calibri", bold=True, color=WHITE, size=11)
header_fill = PatternFill("solid", fgColor=NAVY)
title_font = Font(name="Calibri", bold=True, color=NAVY, size=16)
subtitle_font = Font(name="Calibri", color="595959", size=10, italic=True)
kpi_value_font = Font(name="Calibri", bold=True, color=NAVY, size=15)
kpi_label_font = Font(name="Calibri", color="595959", size=10)
thin = Side(style="thin", color="B4C6E7")
border = Border(left=thin, right=thin, top=thin, bottom=thin)


def style_header_row(ws, row, ncols):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border


def write_table(ws, df, start_row=1, money_cols=(), pct_cols=(), widths=None):
    for j, col in enumerate(df.columns, start=1):
        ws.cell(row=start_row, column=j, value=col)
    style_header_row(ws, start_row, len(df.columns))
    for i, (_, r) in enumerate(df.iterrows(), start=start_row + 1):
        for j, col in enumerate(df.columns, start=1):
            cell = ws.cell(row=i, column=j, value=r[col])
            cell.border = border
            cell.alignment = Alignment(vertical="center")
            if col in money_cols:
                cell.number_format = INR
            if col in pct_cols:
                # values stored as percentages e.g. 21.5 -> display 21.50%
                cell.value = float(r[col]) / 100
                cell.number_format = PCT
            if i % 2 == 0:
                cell.fill = PatternFill("solid", fgColor="F2F7FC")
    ws.freeze_panes = ws.cell(row=start_row + 1, column=1).coordinate
    ws.auto_filter.ref = (
        f"{get_column_letter(1)}{start_row}:"
        f"{get_column_letter(len(df.columns))}{start_row + len(df)}"
    )
    if widths:
        for j, w in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(j)].width = w
    return start_row + len(df)


def main():
    df = pd.read_csv(CLEANED, parse_dates=["Order_Date"])
    monthly = pd.read_csv(REPORTS / "monthly_summary.csv")
    region = pd.read_csv(REPORTS / "region_summary.csv")
    category = pd.read_csv(REPORTS / "category_summary.csv")
    top = pd.read_csv(REPORTS / "top_products.csv")

    total_revenue = df["Sales_Amount_INR"].sum()
    total_profit = df["Profit_INR"].sum()
    orders = len(df)
    aov = total_revenue / orders
    margin = total_profit / total_revenue

    wb = Workbook()

    # ---------- Dashboard ----------
    ws = wb.active
    ws.title = "Dashboard"
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    for col, w in zip("ABCDEFGH", [18, 18, 18, 18, 18, 18, 18, 18]):
        ws.column_dimensions[col].width = w

    ws.merge_cells("A1:H1")
    ws["A1"] = "Sales Performance Dashboard — 2025"
    ws["A1"].font = title_font
    ws.merge_cells("A2:H2")
    ws["A2"] = "Synthetic sample data created for learning/portfolio practice (not real company data) • Prepared by Vedika Desai"
    ws["A2"].font = subtitle_font

    kpis = [
        ("Total Revenue", total_revenue, INR),
        ("Total Profit", total_profit, INR),
        ("Total Orders", orders, '#,##0'),
        ("Avg Order Value", aov, INR),
        ("Profit Margin", margin, PCT),
    ]
    # KPI boxes across B..F area (columns A-B, C-D merged pairs would complicate; use single cols A-E widened)
    for i, (label, value, fmt) in enumerate(kpis):
        col = get_column_letter(1 + i)
        # value cell row 4, label row 5
        v = ws[f"{col}4"]
        v.value = value
        v.number_format = fmt
        v.font = kpi_value_font
        v.alignment = Alignment(horizontal="center", vertical="center")
        v.fill = PatternFill("solid", fgColor=LIGHT)
        v.border = border
        lab = ws[f"{col}5"]
        lab.value = label
        lab.font = kpi_label_font
        lab.alignment = Alignment(horizontal="center")
        lab.border = border
    ws.row_dimensions[4].height = 28
    for col in "ABCDE":
        ws.column_dimensions[col].width = 22

    # Summary tables on dashboard (values; full detail on summary sheets)
    ws["A7"] = "Revenue by Region"
    ws["A7"].font = Font(name="Calibri", bold=True, color=NAVY, size=12)
    reg_small = region[["Region", "Orders", "Revenue_INR", "Profit_INR", "Revenue_Share_Pct"]]
    write_table(ws, reg_small, start_row=8,
                money_cols=("Revenue_INR", "Profit_INR"), pct_cols=("Revenue_Share_Pct",))

    start_cat = 8 + len(reg_small) + 2
    ws.cell(row=start_cat, column=1, value="Revenue by Category").font = Font(
        name="Calibri", bold=True, color=NAVY, size=12)
    cat_small = category[["Category", "Orders", "Revenue_INR", "Profit_INR", "Revenue_Share_Pct"]]
    write_table(ws, cat_small, start_row=start_cat + 1,
                money_cols=("Revenue_INR", "Profit_INR"), pct_cols=("Revenue_Share_Pct",))

    # Helper ranges for charts (monthly on Monthly sheet, region/category above)
    # Charts are added after summary sheets exist; placeholders for positions:
    chart_anchor_monthly = "A32"
    chart_anchor_region = "A48"
    chart_anchor_category = "A64"

    # ---------- Cleaned data ----------
    ws_data = wb.create_sheet("Cleaned_Data")
    widths = [14, 12, 12, 15, 10, 13, 17, 20, 14, 15, 10, 14, 10, 16, 13, 8, 9, 12, 13]
    write_table(
        ws_data, df,
        money_cols=("Unit_Price_INR", "Sales_Amount_INR", "Profit_INR"),
        widths=widths[: len(df.columns)],
    )
    # Discount + margin as %
    for col_name in ["Discount", "Profit_Margin"]:
        if col_name in df.columns:
            j = list(df.columns).index(col_name) + 1
            for i in range(2, len(df) + 2):
                ws_data.cell(row=i, column=j).number_format = PCT

    # ---------- Summary sheets ----------
    ws_m = wb.create_sheet("Monthly")
    write_table(ws_m, monthly, money_cols=("Revenue_INR", "Profit_INR"),
                pct_cols=("Profit_Margin_Pct", "Revenue_MoM_Pct"),
                widths=[12, 13, 10, 16, 16, 11, 17, 16])

    ws_r = wb.create_sheet("Region")
    write_table(ws_r, region, money_cols=("Revenue_INR", "Profit_INR"),
                pct_cols=("Revenue_Share_Pct", "Profit_Margin_Pct"),
                widths=[14, 10, 16, 16, 17, 17])

    ws_c = wb.create_sheet("Category")
    write_table(ws_c, category, money_cols=("Revenue_INR", "Profit_INR"),
                pct_cols=("Revenue_Share_Pct", "Profit_Margin_Pct"),
                widths=[20, 10, 16, 16, 17, 17])

    ws_t = wb.create_sheet("Top_Products")
    write_table(ws_t, top, money_cols=("Revenue_INR", "Profit_INR"),
                pct_cols=("Profit_Margin_Pct",),
                widths=[24, 20, 10, 11, 16, 16, 17])

    # Highlight negative MoM growth on Monthly
    mom_col = list(monthly.columns).index("Revenue_MoM_Pct") + 1
    letter = get_column_letter(mom_col)
    ws_m.conditional_formatting.add(
        f"{letter}2:{letter}{len(monthly) + 1}",
        CellIsRule(operator="lessThan", formula=["0"],
                   font=Font(color="C00000", bold=True)),
    )

    # ---------- Native Excel charts on Dashboard ----------
    # Monthly revenue line chart (data on Monthly sheet: Month_Name col B, Revenue col D)
    line = LineChart()
    line.title = "Monthly Revenue"
    line.y_axis.title = "Revenue (INR)"
    line.x_axis.title = "Month"
    line.style = 2
    line.height = 7.5
    line.width = 15
    data = Reference(ws_m, min_col=4, min_row=1, max_row=len(monthly) + 1)
    cats = Reference(ws_m, min_col=2, min_row=2, max_row=len(monthly) + 1)
    line.add_data(data, titles_from_data=True)
    line.set_categories(cats)
    line.series[0].graphicalProperties.line.solidFill = TEAL
    line.series[0].graphicalProperties.line.width = 32000
    line.series[0].smooth = True
    line.series[0].marker.symbol = "circle"
    line.y_axis.numFmt = '₹#,##0'
    ws.add_chart(line, chart_anchor_monthly)

    # Region revenue bar chart (Region sheet: Region col A, Revenue col C)
    bar_r = BarChart()
    bar_r.type = "col"
    bar_r.title = "Revenue by Region"
    bar_r.y_axis.title = "Revenue (INR)"
    bar_r.style = 10
    bar_r.height = 7.5
    bar_r.width = 15
    bar_r.legend = None
    data = Reference(ws_r, min_col=3, min_row=1, max_row=len(region) + 1)
    cats = Reference(ws_r, min_col=1, min_row=2, max_row=len(region) + 1)
    bar_r.add_data(data, titles_from_data=True)
    bar_r.set_categories(cats)
    bar_r.y_axis.numFmt = '₹#,##0'
    ws.add_chart(bar_r, chart_anchor_region)

    # Category revenue bar chart (Category sheet: Category col A, Revenue col C)
    bar_c = BarChart()
    bar_c.type = "bar"
    bar_c.title = "Revenue by Category"
    bar_c.x_axis.title = "Revenue (INR)"
    bar_c.style = 10
    bar_c.height = 7.5
    bar_c.width = 15
    bar_c.legend = None
    data = Reference(ws_c, min_col=3, min_row=1, max_row=len(category) + 1)
    cats = Reference(ws_c, min_col=1, min_row=2, max_row=len(category) + 1)
    bar_c.add_data(data, titles_from_data=True)
    bar_c.set_categories(cats)
    bar_c.x_axis.numFmt = '₹#,##0'
    ws.add_chart(bar_c, chart_anchor_category)

    # Dashboard is a presentation sheet: no table filter, freeze below the title
    ws.auto_filter.ref = None
    ws.freeze_panes = "A3"
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = "1:2"

    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    print(f"Excel dashboard saved: {OUT}")
    print(f"Sheets: {wb.sheetnames}")


if __name__ == "__main__":
    main()
