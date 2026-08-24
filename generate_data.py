"""
Generates a realistic synthetic Sales & Revenue dataset for the dashboard.
Run once to produce sales_data.csv
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

# ---- Reference dimensions ----
regions = ["North", "South", "East", "West", "Central"]
cities = {
    "North": ["Delhi", "Chandigarh", "Lucknow"],
    "South": ["Chennai", "Bengaluru", "Coimbatore"],
    "East": ["Kolkata", "Bhubaneswar", "Patna"],
    "West": ["Mumbai", "Pune", "Ahmedabad"],
    "Central": ["Bhopal", "Nagpur", "Indore"],
}

categories = {
    "Electronics": ["Smartphone", "Laptop", "Headphones", "Smartwatch", "Tablet"],
    "Apparel": ["T-Shirt", "Jeans", "Jacket", "Sneakers", "Cap"],
    "Home & Kitchen": ["Mixer Grinder", "Cookware Set", "Air Fryer", "Vacuum Cleaner"],
    "Beauty": ["Face Cream", "Shampoo", "Perfume", "Lipstick"],
    "Sports": ["Cricket Bat", "Yoga Mat", "Dumbbells", "Football"],
}

sales_reps = [
    "Aarav Sharma", "Diya Patel", "Kabir Nair", "Meera Iyer", "Rohan Gupta",
    "Sanya Reddy", "Vikram Singh", "Ananya Das", "Arjun Menon", "Priya Verma",
]

channels = ["Online", "In-Store", "Marketplace"]
payment_modes = ["Credit Card", "UPI", "Net Banking", "Cash on Delivery", "Debit Card"]

# ---- Base unit price per product (₹) ----
base_price = {
    "Smartphone": 18000, "Laptop": 55000, "Headphones": 2500, "Smartwatch": 4500, "Tablet": 16000,
    "T-Shirt": 600, "Jeans": 1500, "Jacket": 3200, "Sneakers": 2800, "Cap": 350,
    "Mixer Grinder": 2200, "Cookware Set": 3500, "Air Fryer": 5200, "Vacuum Cleaner": 6500,
    "Face Cream": 450, "Shampoo": 300, "Perfume": 1800, "Lipstick": 550,
    "Cricket Bat": 2500, "Yoga Mat": 800, "Dumbbells": 1500, "Football": 900,
}

start_date = datetime(2024, 1, 1)
end_date = datetime(2025, 12, 31)
n_rows = 6000

rows = []
date_range_days = (end_date - start_date).days

for i in range(n_rows):
    order_date = start_date + timedelta(days=int(np.random.randint(0, date_range_days)))
    # Add mild seasonality: boost sales in Oct-Dec (festive season)
    month = order_date.month
    seasonal_boost = 1.4 if month in (10, 11, 12) else (1.15 if month in (1, 6) else 1.0)

    region = np.random.choice(regions, p=[0.22, 0.24, 0.18, 0.22, 0.14])
    city = np.random.choice(cities[region])
    category = np.random.choice(list(categories.keys()), p=[0.28, 0.24, 0.18, 0.16, 0.14])
    product = np.random.choice(categories[category])
    rep = np.random.choice(sales_reps)
    channel = np.random.choice(channels, p=[0.5, 0.3, 0.2])
    payment = np.random.choice(payment_modes)

    qty = max(1, int(np.random.poisson(2) + 1))
    unit_price = base_price[product] * np.random.uniform(0.9, 1.1)
    discount_pct = np.random.choice([0, 0, 0, 5, 10, 15, 20], p=[0.35,0.15,0.1,0.15,0.15,0.06,0.04])
    gross = unit_price * qty * seasonal_boost
    discount_amt = gross * (discount_pct / 100)
    revenue = round(gross - discount_amt, 2)
    cost = round(revenue * np.random.uniform(0.55, 0.75), 2)
    profit = round(revenue - cost, 2)

    rows.append({
        "OrderID": f"ORD{100000+i}",
        "OrderDate": order_date.strftime("%Y-%m-%d"),
        "Region": region,
        "City": city,
        "Category": category,
        "Product": product,
        "SalesRep": rep,
        "Channel": channel,
        "PaymentMode": payment,
        "Quantity": qty,
        "UnitPrice": round(unit_price, 2),
        "DiscountPct": discount_pct,
        "Revenue": revenue,
        "Cost": cost,
        "Profit": profit,
    })

df = pd.DataFrame(rows)
df = df.sort_values("OrderDate").reset_index(drop=True)
df.to_csv("sales_data.csv", index=False)
print(f"Generated {len(df)} rows -> sales_data.csv")
print(df.head())
