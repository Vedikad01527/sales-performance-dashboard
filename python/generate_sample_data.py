"""Generate the synthetic (sample) raw sales dataset used in this project.

This is NOT real company data. It was created for learning/portfolio practice.
Run from the project root:
    python3 python/generate_sample_data.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw_sales_data.csv"

rng = np.random.default_rng(42)

# region -> cities
REGIONS = {
    "West": ["Pune", "Mumbai", "Ahmedabad"],
    "South": ["Bengaluru", "Chennai", "Hyderabad"],
    "North": ["Delhi", "Jaipur", "Lucknow"],
    "East": ["Kolkata", "Patna", "Bhubaneswar"],
    "Central": ["Indore", "Nagpur", "Bhopal"],
}

# category -> ({product: unit price range INR}, base profit margin range)
CATALOG = {
    "Electronics": (
        {"Smartphone": (9999, 54999), "Laptop": (32999, 74999),
         "Wireless Earbuds": (1299, 7999), "Smart Watch": (2999, 24999),
         "Bluetooth Speaker": (1499, 12999)},
        (0.08, 0.22),
    ),
    "Furniture": (
        {"Office Chair": (5999, 18999), "Study Desk": (4999, 15999),
         "Bookshelf": (3999, 14999), "Sofa Set": (18999, 54999),
         "Wardrobe": (12999, 39999)},
        (0.15, 0.32),
    ),
    "Clothing": (
        {"Cotton T-Shirt": (499, 1499), "Denim Jeans": (999, 3499),
         "Formal Shirt": (799, 2499), "Ethnic Kurta": (899, 3999),
         "Running Shoes": (1499, 5999)},
        (0.25, 0.45),
    ),
    "Home & Kitchen": (
        {"Mixer Grinder": (2499, 8999), "Air Fryer": (3999, 12999),
         "Dinner Set": (1299, 5999), "Cookware Set": (1999, 9999),
         "Water Purifier": (8999, 18999)},
        (0.18, 0.35),
    ),
    "Sports & Fitness": (
        {"Yoga Mat": (499, 1999), "Dumbbell Set": (1499, 8999),
         "Cycling Helmet": (999, 4499), "Badminton Racket": (799, 5999),
         "Fitness Band": (1499, 4999)},
        (0.20, 0.40),
    ),
}

SEGMENTS = ["Consumer", "Corporate", "Home Office", "Small Business"]
CHANNELS = ["Online", "Retail Store", "Marketplace", "Direct Sales"]
PAYMENTS = ["UPI", "Credit Card", "Debit Card", "Net Banking", "Cash on Delivery"]

N_ORDERS = 1200

# Seasonal weights by month (festive bump Oct-Nov, dip Feb)
month_weights = np.array([0.85, 0.70, 0.90, 0.88, 0.95, 0.92, 0.90, 0.95, 1.00, 1.35, 1.30, 1.10])
month_weights = month_weights / month_weights.sum()

rows = []
start = pd.Timestamp("2025-01-01")
for i in range(1, N_ORDERS + 1):
    month = int(rng.choice(np.arange(1, 13), p=month_weights))
    day = int(rng.integers(1, 29))
    order_date = pd.Timestamp(2025, month, day)

    region = str(rng.choice(list(REGIONS.keys()), p=[0.28, 0.27, 0.22, 0.12, 0.11]))
    city = str(rng.choice(REGIONS[region]))
    category = str(rng.choice(list(CATALOG.keys()), p=[0.32, 0.16, 0.24, 0.17, 0.11]))
    products, (mlo, mhi) = CATALOG[category]
    product = str(rng.choice(list(products.keys())))
    lo, hi = products[product]

    # Product-flavoured price: keep within category band, rounded to nearest rupee ending 9-ish
    unit_price = float(np.round(rng.uniform(lo, hi) / 10) * 10 - 1)
    quantity = int(rng.choice([1, 1, 1, 2, 2, 3, 4, 5]))
    discount = float(rng.choice([0, 0, 0.05, 0.10, 0.10, 0.15, 0.20, 0.25, 0.30]))
    gross = unit_price * quantity
    sales_amount = round(gross * (1 - discount), 2)
    margin = float(rng.uniform(mlo, mhi)) - discount * 0.35
    profit = round(sales_amount * margin, 2)

    customer_id = f"CUST-{int(rng.integers(1, 451)):04d}"

    rows.append(
        {
            "Order_ID": f"ORD-2025-{i:04d}",
            "Order_Date": order_date,
            "Customer_ID": customer_id,
            "Customer_Segment": str(rng.choice(SEGMENTS, p=[0.52, 0.18, 0.17, 0.13])),
            "Region": region,
            "City": city,
            "Category": category,
            "Product": product,
            "Sales_Channel": str(rng.choice(CHANNELS, p=[0.45, 0.27, 0.20, 0.08])),
            "Payment_Mode": str(rng.choice(PAYMENTS, p=[0.38, 0.22, 0.17, 0.10, 0.13])),
            "Quantity": quantity,
            "Unit_Price_INR": unit_price,
            "Discount": discount,
            "Sales_Amount_INR": sales_amount,
            "Profit_INR": profit,
        }
    )

df = pd.DataFrame(rows).sort_values("Order_Date").reset_index(drop=True)

# ---- Intentional messiness for cleaning practice ----
# 1) Mixed date formats: most ISO, some DD/MM/YYYY, some DD-Mon-YYYY
def fmt_date(d, r):
    if r < 0.70:
        return d.strftime("%Y-%m-%d")
    elif r < 0.88:
        return d.strftime("%d/%m/%Y")
    return d.strftime("%d-%b-%Y")

df["Order_Date"] = [fmt_date(d, r) for d, r in zip(df["Order_Date"], rng.random(len(df)))]

# 2) Inconsistent casing / stray spaces in Region and Category (~8% of rows)
for col in ["Region", "Category"]:
    mask = rng.random(len(df)) < 0.08
    variants = []
    for v in df.loc[mask, col]:
        choice = rng.random()
        variants.append(v.lower() if choice < 0.4 else v.upper() if choice < 0.7 else f"  {v} ")
    df.loc[mask, col] = variants

# 3) Missing values: Profit (~2%), Discount (~1.5%), City (~1%)
for col, frac in [("Profit_INR", 0.02), ("Discount", 0.015), ("City", 0.01)]:
    idx = rng.choice(df.index, size=int(len(df) * frac), replace=False)
    df.loc[idx, col] = np.nan

# 4) Exact duplicate rows (~1.5%)
dupes = df.sample(n=18, random_state=7)
df = pd.concat([df, dupes], ignore_index=True)
df = df.sample(frac=1, random_state=11).reset_index(drop=True)  # shuffle

OUT.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT, index=False)
print(f"Wrote {len(df)} rows to {OUT}")
print(df.head(3).to_string())
