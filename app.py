# app.py
import pandas as pd
import streamlit as st
import plotly.express as px
import io

st.set_page_config(page_title="E-commerce Sales Dashboard", layout="wide")

# ---------------------
# Helper / Load Data
# ---------------------
@st.cache_data
def load_data(path="data/sales_data.csv"):
    df = pd.read_csv(path)
    # ensure types
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["quantity"] = df["quantity"].astype(int)
    df["price"] = df["price"].astype(float)
    df["total_sales"] = df["quantity"] * df["price"]
    return df

df = load_data()

# ---------------------
# Sidebar - Filters
# ---------------------
st.sidebar.header("Filters")

min_date = df["order_date"].min().date()
max_date = df["order_date"].max().date()
date_range = st.sidebar.date_input("Date range", [min_date, max_date], min_value=min_date, max_value=max_date)

# product filter (if product_id present)
product_options = sorted(df["product_id"].unique())
selected_products = st.sidebar.multiselect("Product (IDs)", options=product_options, default=product_options[:5])

# optional: add customer filter
customer_options = sorted(df["customer_id"].unique())
selected_customers = st.sidebar.multiselect("Customers (top 20)", options=customer_options[:50], default=[])

# apply filters
start_date, end_date = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
mask = (df["order_date"] >= start_date) & (df["order_date"] <= end_date)
if selected_products:
    mask &= df["product_id"].isin(selected_products)
if selected_customers:
    mask &= df["customer_id"].isin(selected_customers)
filtered = df.loc[mask].copy()

# ---------------------
# Top area - Title & KPIs
# ---------------------
st.title("📊 E-commerce Sales Dashboard")
st.markdown("**Interactive sales dashboard** — filter by date / product on the left. Data source: `data/sales_data.csv`.")

# KPI calculations
total_revenue = filtered["total_sales"].sum()
total_orders = filtered.shape[0]
unique_customers = filtered["customer_id"].nunique()
avg_order_value = filtered["total_sales"].mean() if total_orders > 0 else 0.0

k1, k2, k3, k4 = st.columns([2,1,1,1])
k1.metric("💰 Total Revenue", f"${total_revenue:,.2f}")
k2.metric("🧾 Total Orders", f"{total_orders:,}")
k3.metric("👥 Unique Customers", f"{unique_customers:,}")
k4.metric("📦 Avg Order Value", f"${avg_order_value:,.2f}")

# ---------------------
# Download filtered data
# ---------------------
def get_table_download_csv(df_):
    towrite = io.StringIO()
    df_.to_csv(towrite, index=False)
    return towrite.getvalue()

csv_data = get_table_download_csv(filtered)
st.download_button(label="⬇️ Download filtered data as CSV", data=csv_data, file_name="filtered_sales.csv", mime="text/csv")

st.markdown("---")

# ---------------------
# Charts - Monthly Revenue (Plotly)
# ---------------------
st.subheader("Monthly Revenue Trend")
if not filtered.empty:
    monthly = (filtered.set_index("order_date")
               .resample("M")["total_sales"]
               .sum()
               .reset_index())
    monthly["month"] = monthly["order_date"].dt.strftime("%Y-%m")
    fig_month = px.line(monthly, x="month", y="total_sales", markers=True,
                        labels={"month":"Month", "total_sales":"Revenue ($)"},
                        title="Monthly Revenue")
    fig_month.update_layout(xaxis_tickangle=-45, height=420)
    st.plotly_chart(fig_month, use_container_width=True)
else:
    st.info("No data for the selected filters.")

# ---------------------
# Charts - Top Products
# ---------------------
st.subheader("Top Products by Revenue")
if not filtered.empty:
    top_products = (filtered.groupby("product_id")["total_sales"]
                    .sum()
                    .sort_values(ascending=False)
                    .reset_index()
                    .head(10))
    fig_top = px.bar(top_products, x="product_id", y="total_sales",
                     labels={"product_id":"Product ID", "total_sales":"Revenue ($)"},
                     title="Top Products by Revenue (Top 10)")
    fig_top.update_layout(height=420)
    st.plotly_chart(fig_top, use_container_width=True)
else:
    st.info("No data for the selected filters.")

# ---------------------
# Charts - Top Customers by Frequency & Revenue
# ---------------------
st.subheader("Top Customers")
if not filtered.empty:
    colA, colB = st.columns(2)
    with colA:
        freq = filtered["customer_id"].value_counts().head(10).reset_index()
        freq.columns = ["customer_id", "orders_count"]
        fig_freq = px.bar(freq, x="customer_id", y="orders_count", title="Top 10 Customers by Order Count",
                          labels={"customer_id":"Customer ID", "orders_count":"Orders"})
        st.plotly_chart(fig_freq, use_container_width=True)
    with colB:
        cust_rev = (filtered.groupby("customer_id")["total_sales"]
                    .sum().sort_values(ascending=False).head(10).reset_index())
        fig_custrev = px.bar(cust_rev, x="customer_id", y="total_sales", title="Top 10 Customers by Revenue",
                             labels={"customer_id":"Customer ID", "total_sales":"Revenue ($)"})
        st.plotly_chart(fig_custrev, use_container_width=True)
else:
    st.info("No data for the selected filters.")

# ---------------------
# Optional: data preview
# ---------------------
with st.expander("Show filtered raw data (first 200 rows)"):
    st.dataframe(filtered.sort_values("order_date", ascending=False).head(200))
