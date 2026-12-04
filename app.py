from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Business KPI Dashboard", page_icon="📊", layout="wide")

COLOR = "#2563EB"  # one accent color used in every chart
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
ISO = {
    "India": "IND", "United States": "USA", "United Kingdom": "GBR",
    "Germany": "DEU", "Australia": "AUS", "United Arab Emirates": "ARE",
    "Singapore": "SGP", "Canada": "CAN",
}


# ---------- 1. Load data (cached) ----------
def find_file(name):
    # look in data/, then data/data/, then the top level
    for p in (Path("data") / name, Path("data/data") / name, Path(name)):
        if p.exists():
            return p
    raise FileNotFoundError(name)


@st.cache_data
def load_data():
    orders = pd.read_csv(find_file("orders.csv"), parse_dates=["order_date"])
    customers = pd.read_csv(find_file("customers.csv"), parse_dates=["signup_date", "churn_date"])
    spend = pd.read_csv(find_file("marketing_spend.csv"), parse_dates=["month"])
    orders = orders.merge(customers[["customer_id", "channel"]], on="customer_id")
    return orders, customers, spend

orders, customers, spend = load_data()

# ---------- 2. Sidebar filters (slicers) ----------
st.sidebar.header("Filters")

min_d = orders["order_date"].min().date()
max_d = orders["order_date"].max().date()
date_range = st.sidebar.date_input(
    "Date range", value=(min_d, max_d), min_value=min_d, max_value=max_d
)
if len(date_range) != 2:
    st.info("Pick both a start date and an end date in the sidebar.")
    st.stop()

countries = sorted(orders["country"].unique())
categories = sorted(orders["category"].unique())
channels = sorted(customers["channel"].unique())

sel_countries = st.sidebar.multiselect("Country", countries, default=countries)
sel_categories = st.sidebar.multiselect("Category", categories, default=categories)
sel_channels = st.sidebar.multiselect("Acquisition channel", channels, default=channels)

start = pd.Timestamp(date_range[0])
end = pd.Timestamp(date_range[1])

# ---------- 3. Apply the filters ----------
f_orders = orders[
    (orders["order_date"] >= start) & (orders["order_date"] <= end)
    & orders["country"].isin(sel_countries)
    & orders["category"].isin(sel_categories)
    & orders["channel"].isin(sel_channels)
]

f_new = customers[
    (customers["signup_date"] >= start) & (customers["signup_date"] <= end)
    & customers["country"].isin(sel_countries)
    & customers["channel"].isin(sel_channels)
]

base = customers[
    (customers["signup_date"] <= end)
    & customers["country"].isin(sel_countries)
    & customers["channel"].isin(sel_channels)
]
churned = base[(base["churn_date"] >= start) & (base["churn_date"] <= end)]

start_month = start.to_period("M").to_timestamp()
f_spend = spend[
    (spend["month"] >= start_month) & (spend["month"] <= end)
    & spend["channel"].isin(sel_channels)
    & spend["country"].isin(sel_countries)
]

# ---------- 4. KPI calculations ----------
def safe_div(a, b):
    return a / b if b else 0


revenue = f_orders["order_value"].sum()
aov = safe_div(revenue, len(f_orders))
cac = safe_div(f_spend["spend"].sum(), len(f_new))
churn_rate = safe_div(len(churned), len(base)) * 100

# ---------- 5. LEVEL 1: title + KPI cards ----------
st.title("Business KPI Dashboard")
st.caption(
    f"Showing {len(f_orders):,} orders from {start:%d %b %Y} to {end:%d %b %Y}"
)

if f_orders.empty:
    st.warning("No data for the selected filters. Widen the date range or tick more options.")
    st.stop()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Revenue", f"Rs {revenue:,.0f}", border=True)
c2.metric("Customer Acquisition Cost", f"Rs {cac:,.0f}", border=True)
c3.metric("Churn Rate", f"{churn_rate:.1f}%", border=True)
c4.metric("Average Order Value", f"Rs {aov:,.0f}", border=True)

# ---------- 6. LEVEL 2: revenue trend ----------
with st.container(border=True):
    st.subheader("Revenue trend")
    trend = (
        f_orders.groupby(f_orders["order_date"].dt.to_period("M").dt.to_timestamp())["order_value"]
        .sum().reset_index()
    )
    trend.columns = ["month", "revenue"]
    fig_trend = px.area(
        trend, x="month", y="revenue",
        labels={"month": "", "revenue": "Revenue (Rs)"},
        color_discrete_sequence=[COLOR],
    )
    fig_trend.update_layout(height=340, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig_trend, width="stretch")

# ---------- 7. LEVEL 3: map + category ----------
left, right = st.columns([3, 2])

with left:
    with st.container(border=True):
        st.subheader("Revenue by country")
        geo = f_orders.groupby("country")["order_value"].sum().reset_index()
        geo.columns = ["country", "revenue"]
        geo["iso"] = geo["country"].map(ISO)
        fig_map = px.choropleth(
            geo, locations="iso", color="revenue", hover_name="country",
            color_continuous_scale="Blues", labels={"revenue": "Revenue (Rs)"},
        )
        fig_map.update_geos(showframe=False, showcoastlines=False,
                            projection_type="natural earth")
        fig_map.update_layout(height=360, margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig_map, width="stretch")

with right:
    with st.container(border=True):
        st.subheader("Revenue by category")
        cat = (
            f_orders.groupby("category")["order_value"].sum()
            .reset_index().sort_values("order_value")
        )
        fig_cat = px.bar(
            cat, x="order_value", y="category", orientation="h",
            labels={"order_value": "Revenue (Rs)", "category": ""},
            color_discrete_sequence=[COLOR],
        )
        fig_cat.update_layout(height=360, margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig_cat, width="stretch")

# ---------- 8. LEVEL 4: drill-downs in tabs ----------
with st.container(border=True):
    st.subheader("Explore the details")
    tab_time, tab_prod = st.tabs(["Time drill-down", "Category → Product drill-down"])

    # --- time drill-down ---
    with tab_time:
        t = f_orders.copy()
        t["year"] = t["order_date"].dt.year
        t["quarter"] = t["order_date"].dt.quarter
        t["month"] = t["order_date"].dt.month

        col_y, col_q = st.columns(2)
        year_options = ["All years"] + sorted(t["year"].unique().tolist())
        sel_year = col_y.selectbox("Year", year_options)

        if sel_year == "All years":
            quarter_options = ["All quarters"]
        else:
            qs = sorted(t[t["year"] == sel_year]["quarter"].unique().tolist())
            quarter_options = ["All quarters"] + [f"Q{q}" for q in qs]
        sel_q = col_q.selectbox("Quarter", quarter_options,
                                disabled=(sel_year == "All years"))

        if sel_year == "All years":
            d = t.groupby("year")["order_value"].sum().reset_index()
            d["label"] = d["year"].astype(str)
            chart_title = "Revenue by year"
        elif sel_q == "All quarters":
            d = t[t["year"] == sel_year].groupby("quarter")["order_value"].sum().reset_index()
            d["label"] = "Q" + d["quarter"].astype(str)
            chart_title = f"Revenue by quarter, {sel_year}"
        else:
            q_num = int(sel_q[1])
            d = (t[(t["year"] == sel_year) & (t["quarter"] == q_num)]
                 .groupby("month")["order_value"].sum().reset_index())
            d["label"] = d["month"].apply(lambda m: MONTHS[m - 1])
            chart_title = f"Revenue by month, {sel_q} {sel_year}"

        fig_time = px.bar(
            d, x="label", y="order_value", text_auto=".3s",
            labels={"label": "", "order_value": "Revenue (Rs)"},
            color_discrete_sequence=[COLOR],
        )
        fig_time.update_layout(height=340, margin=dict(l=10, r=10, t=40, b=10),
                               title=chart_title)
        st.plotly_chart(fig_time, width="stretch")

    # --- category -> product drill-down ---
    with tab_prod:
        options = ["All categories"] + sorted(f_orders["category"].unique())
        drill = st.selectbox("Drill down into a category", options)

        prod_data = f_orders if drill == "All categories" else f_orders[f_orders["category"] == drill]
        prod = (
            prod_data.groupby("product")["order_value"].sum()
            .reset_index().sort_values("order_value").tail(10)
        )
        title = "Top products (all categories)" if drill == "All categories" else f"Products in {drill}"
        fig_prod = px.bar(
            prod, x="order_value", y="product", orientation="h",
            labels={"order_value": "Revenue (Rs)", "product": ""},
            color_discrete_sequence=[COLOR],
        )
        fig_prod.update_layout(height=340, margin=dict(l=10, r=10, t=40, b=10), title=title)
        st.plotly_chart(fig_prod, width="stretch")
