import pandas as pd

# 1. Load the three data files
orders = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
customers = pd.read_csv("data/customers.csv", parse_dates=["signup_date", "churn_date"])
spend = pd.read_csv("data/marketing_spend.csv", parse_dates=["month"])

# 2. Revenue = sum of all order values
revenue = orders["order_value"].sum()

# 3. Average Order Value = revenue / number of orders
num_orders = len(orders)
aov = revenue / num_orders

# 4. CAC = total marketing spend / number of customers acquired
total_spend = spend["spend"].sum()
new_customers = len(customers)
cac = total_spend / new_customers

# 5. Churn rate = churned customers / total customers * 100
churned = customers["churn_date"].notna().sum()
churn_rate = churned / len(customers) * 100

# 6. Print the results
print(f"Revenue:           Rs {revenue:,.0f}")
print(f"Orders:            {num_orders:,}")
print(f"Average Order Val: Rs {aov:,.0f}")
print(f"Marketing spend:   Rs {total_spend:,.0f}")
print(f"Customers:         {new_customers:,}")
print(f"CAC:               Rs {cac:,.0f}")
print(f"Churned customers: {churned:,}")
print(f"Churn rate:        {churn_rate:.1f}%")