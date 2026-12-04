import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(42)
START = pd.Timestamp("2024-01-01")
END = pd.Timestamp("2026-11-30")
N_CUSTOMERS = 3000

countries = ["India", "United States", "United Kingdom", "Germany",
             "Australia", "United Arab Emirates", "Singapore", "Canada"]
country_p = [0.35, 0.20, 0.10, 0.08, 0.08, 0.07, 0.06, 0.06]
channels = ["Organic", "Paid Search", "Social Media", "Email", "Referral"]
channel_p = [0.25, 0.25, 0.25, 0.10, 0.15]
cost_per_customer = {"Organic": 150, "Paid Search": 900,
                     "Social Media": 700, "Email": 300, "Referral": 400}

categories = {
    "Electronics": [("Headphones", 2500), ("Smartwatch", 6000), ("Speaker", 3500)],
    "Fashion": [("Sneakers", 3000), ("Jacket", 4000), ("Handbag", 2800)],
    "Home & Kitchen": [("Air Fryer", 5500), ("Mixer", 3200), ("Cookware Set", 4500)],
    "Beauty": [("Skincare Kit", 1800), ("Perfume", 2600), ("Hair Dryer", 2200)],
}
cat_names = list(categories)

# ---- customers ----
total_days = (END - START).days
customers = []
for i in range(N_CUSTOMERS):
    signup = START + pd.Timedelta(days=int(rng.integers(0, total_days)))
    churn_date = pd.NaT
    if rng.random() < 0.35:                       # about 35% eventually churn
        cd = signup + pd.Timedelta(days=int(rng.integers(60, 500)))
        if cd <= END:
            churn_date = cd
    customers.append({
        "customer_id": f"C{i+1:05d}",
        "signup_date": signup,
        "country": rng.choice(countries, p=country_p),
        "channel": rng.choice(channels, p=channel_p),
        "churn_date": churn_date,
    })
customers = pd.DataFrame(customers)

# ---- orders ----
orders = []
oid = 1
for _, c in customers.iterrows():
    end = c["churn_date"] if pd.notna(c["churn_date"]) else END
    span = max((end - c["signup_date"]).days, 1)
    n_orders = int(rng.poisson(3)) + 1
    for off in np.sort(rng.integers(0, span + 1, n_orders)):
        cat = cat_names[int(rng.integers(0, len(cat_names)))]
        product, base = categories[cat][int(rng.integers(0, 3))]
        qty = int(rng.integers(1, 3))
        orders.append({
            "order_id": f"O{oid:06d}",
            "order_date": c["signup_date"] + pd.Timedelta(days=int(off)),
            "customer_id": c["customer_id"],
            "country": c["country"],
            "category": cat,
            "product": product,
            "quantity": qty,
            "order_value": round(base * qty * rng.uniform(0.8, 1.3), 2),
        })
        oid += 1
orders = pd.DataFrame(orders)

# ---- marketing spend (monthly, by channel and country) ----
customers["signup_month"] = customers["signup_date"].dt.to_period("M").dt.to_timestamp()
new_by = customers.groupby(["signup_month", "channel", "country"]).size().reset_index(name="n")
new_by["spend"] = [round(r.n * cost_per_customer[r.channel] * rng.uniform(0.8, 1.2), 2)
                   for r in new_by.itertuples()]
spend = new_by.rename(columns={"signup_month": "month"})[["month", "channel", "country", "spend"]]
# ---- save ----
Path("data").mkdir(exist_ok=True)
customers.drop(columns="signup_month").to_csv("data/customers.csv", index=False)
orders.to_csv("data/orders.csv", index=False)
spend.to_csv("data/marketing_spend.csv", index=False)

print("customers:", len(customers))
print("orders:", len(orders))
print("total revenue:", round(orders["order_value"].sum()))
print("done, files saved in the data folder")