# kpi-dashboard
# Business KPI Dashboard

An interactive business dashboard built with Streamlit and Plotly for the Rabtech Academy Task 5 (Interactive Dashboard & KPI Visualizations).

**Live dashboard:** https://kpi-dashboard-bkzxgw2vsf6bb9sjlq6db2.streamlit.app/
**Dashboard PDF export:** [Dashboard_PDF.pdf](Dashboard_PDF.pdf)
**Executive Decision Report (Task 6):** [Executive_Decision_Report.pdf](Executive_Decision_Report.pdf)

## KPIs
- **Revenue**: total order value
- **Customer Acquisition Cost (CAC)**: marketing spend / new customers
- **Churn Rate**: churned customers / customers acquired by the end date
- **Average Order Value (AOV)**: revenue / number of orders

## Features
- KPI cards that update with every filter
- Revenue trendline (area chart)
- Geographic heatmap of revenue by country
- Slicers: date range, country, category, acquisition channel
- Drill-down: Year > Quarter > Month, and Category > Product
- Layout ordered by visual hierarchy: KPIs, trend, breakdowns, then details

## Data
Sample business data (3,000 customers, 12,090 orders, Jan 2024 to Nov 2026) generated with `generate_data.py`.

## Tech
Python, Streamlit, Plotly, pandas
