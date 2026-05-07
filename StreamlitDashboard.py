
import streamlit as st
import pandas as pd
import snowflake.connector
import time
from streamlit_autorefresh import st_autorefresh
import plotly.express as px
 
 
# ---------------------------
# Page Config
# ---------------------------
st.set_page_config(page_title="Inventory AI", layout="wide")

# ---------------------------
# Auto Refresh (10 sec)
# ---------------------------
# st_autorefresh(interval=10000, key="refresh")
st_autorefresh(interval=5000, key="refresh")
 
# ---------------------------
# SaaS Styling
# ---------------------------
st.markdown("""
<style>
body { background-color: #0e1117; color: white; }
 
.title {
    text-align: center;
    font-size: 42px;
    font-weight: bold;
}
 
.card {
    background-color: #1c1f26;
    padding: 20px;
    border-radius: 12px;
    text-align: center;
}
 
.metric { font-size: 32px; font-weight: bold; }
.label { font-size: 16px; color: #9ca3af; }
 
.section {
    font-size: 24px;
    margin-top: 20px;
}
</style>
""", unsafe_allow_html=True)
 
# ---------------------------
# Title
# ---------------------------
st.markdown("<div class='title'>Inventory Intelligence Platform</div>", unsafe_allow_html=True)
 
# ---------------------------
# Snowflake Connection
# ---------------------------
conn = snowflake.connector.connect(
    user = '',
    password = '',
    account = '',
    warehouse = '',
    database= '',
    schema = ''
)
 
# ---------------------------
# Load Data
# ---------------------------

# conn.cursor().execute("alter session set TIMEZONE = 'Asia/Kolkata'")

alerts = pd.read_sql("SELECT * FROM alerts ORDER BY CREATED_AT DESC", conn)
inventory = pd.read_sql("SELECT * FROM inventory", conn)
 


# demand_used = (
#     alerts.groupby(["STORE_ID", "PRODUCT_ID"])["DEMAND"]
#     .sum()
#     .reset_index()
# )
 
latest_alerts = pd.read_sql("""
    SELECT * FROM (
        SELECT *, ROW_NUMBER() OVER (PARTITION BY store_id, product_id ORDER BY created_at DESC) as rn
        FROM alerts
    ) WHERE rn = 1
""", conn)

inventory_live = pd.merge(
    inventory,
    # demand_used,
    latest_alerts[['STORE_ID', 'PRODUCT_ID', 'DEMAND']],
    on=["STORE_ID", "PRODUCT_ID"],
    how="left"
)

inventory_live["DEMAND"] = inventory_live["DEMAND"].fillna(0)
 
# inventory_live["live_stock"] = (
#     inventory_live["STOCK_QUANTITY"] - inventory_live["DEMAND"]
# ).clip(lower=0)
 
inventory_live["live_stock"] = (
    inventory_live["STOCK_QUANTITY"])

# ---------------------------
# Sidebar Filters
# ---------------------------
st.sidebar.header("Filters")
 
store = st.sidebar.selectbox(
    "Store",
    inventory_live["STORE_ID"].unique()
)
 
products = st.sidebar.multiselect(
    "Products",
    inventory_live[inventory_live["STORE_ID"] == store]["PRODUCT_ID"].unique(),
    default=inventory_live[inventory_live["STORE_ID"] == store]["PRODUCT_ID"].unique()[:1]
)

# Filtered Inventory
inv_filtered = inventory_live[
    (inventory_live["STORE_ID"] == store) &
    (inventory_live["PRODUCT_ID"].isin(products))
]
 
# Filtered Alerts (for charts)
filtered_alerts = alerts[
    (alerts["STORE_ID"] == store) &
    (alerts["PRODUCT_ID"].isin(products))
]
 

# ---------------------------
# KPI Cards (Filtered + Live)
# ---------------------------
total_products = inv_filtered.shape[0]
total_stock = inv_filtered["live_stock"].sum()
 
out_of_stock = inv_filtered[inv_filtered["live_stock"] == 0]
 
critical = inv_filtered[
    (inv_filtered["live_stock"] > 0) &
    (inv_filtered["live_stock"] <= inv_filtered["DEMAND"] * 2.0)
]
 
col1, col2, col3, col4 = st.columns(4)
 
col1.markdown(f"<div class='card'><div class='metric' style='color:#0bf5e9'>{total_products}</div><div class='label'>Products</div></div>", unsafe_allow_html=True)
 
col2.markdown(f"<div class='card'><div class='metric' style='color:#22c55e'>{int(total_stock)}</div><div class='label'>Live Stock</div></div>", unsafe_allow_html=True)
 
col3.markdown(f"<div class='card'><div class='metric' style='color:#ef4444'>{len(out_of_stock)}</div><div class='label'>Out of Stock</div></div>", unsafe_allow_html=True)
 
col4.markdown(f"<div class='card'><div class='metric' style='color:#f59e0b'>{len(critical)}</div><div class='label'>Critical</div></div>", unsafe_allow_html=True)

# ---------------------------
# 🥧 Stock Health Pie Chart
# ---------------------------
st.markdown("<div class='section'>🥧 Stock Health Distribution</div>", unsafe_allow_html=True)
 
def get_health(row):
    if row["live_stock"] == 0:
        return "Out of Stock"
    if row["live_stock"] <= row["DEMAND"] * 2.0:
        return "Critical"
    # if row["live_stock"] < row["DEMAND"]*4.0:
    #     return "Low"
   
    return "Healthy"
 
df = inv_filtered.copy()
df["health"] = df.apply(get_health, axis=1)
 
df["hover"] = (
    "Product ID: " + df["PRODUCT_ID"].astype(str) +
    "<br>Stock Left: " + df["live_stock"].astype(str)
)
 
health_counts = df.groupby("health").size().reset_index(name="count")
 
hover_info = df.groupby("health")["hover"].apply(lambda x: "<br>".join(x[:5])).reset_index()
 
health_counts = pd.merge(health_counts, hover_info, on="health")
 
fig = px.pie(
    health_counts,
    names="health",
    values="count",
    hole=0.4,
    color="health",
    color_discrete_map={
        "Out of Stock": "#ef4444",
        "Critical": "#f59e0b",
        "Low": "#facc15",
        "Healthy": "#22c55e"
    }
)
 
fig.update_traces(
    hovertemplate="<b>%{label}</b><br>Count: %{value}<br><br>%{customdata}",
    customdata=health_counts["hover"]
)
 
st.plotly_chart(fig, use_container_width=True)

# ---------------------------
# 🚨 Recent Alerts
# ---------------------------
st.markdown("<div class='section'>🚨 Recent Alerts</div>", unsafe_allow_html=True)
 
recent = filtered_alerts.sort_values("CREATED_AT", ascending=False).head(5)
st.dataframe(recent, use_container_width=True)
 
# ---------------------------
# 📈 Demand Comparison
# ---------------------------
st.markdown("<div class='section'>📈 Demand Comparison</div>", unsafe_allow_html=True)
 
if not filtered_alerts.empty:
    df_chart = filtered_alerts.sort_values("CREATED_AT").tail(20)
    df_chart["time"] = pd.to_datetime(df_chart["CREATED_AT"])
 
    pivot = df_chart.pivot_table(index="time", columns="PRODUCT_ID", values="DEMAND")
 
    st.line_chart(pivot)
 
# ---------------------------
# 🔮 DEMAND Direction
# ---------------------------
st.markdown("<div class='section'>🔮 Demand Direction</div>", unsafe_allow_html=True)
 
if not filtered_alerts.empty:
    df_pred = filtered_alerts.sort_values("CREATED_AT").tail(20)
    df_pred["time"] = pd.to_datetime(df_pred["CREATED_AT"])
 
    df_pred["predicted"] = df_pred["DEMAND"].rolling(3).mean()
 
    st.line_chart(df_pred.set_index("time")[["DEMAND", "predicted"]])
    st.caption("Trend-based prediction")
 

 
# ---------------------------
# AI INSIGHTS
# ---------------------------
@st.cache_data(ttl=10)
def get_insights(store):
    return pd.read_sql(f"""

    select 
    store_id,
    product_id,
    demand, stock,
    snowflake.cortex.complete(
    'llama3.1-8b', 
    'You are an inventory analyst. Given the data below, provide a clear 1-2 sentence summary: what is the problem and what action should the store take. Be direct and simple and crisp.

    Store: '||store_id||', Product_id: '||product_id||', Demand: '||demand||', Stock: '||stock) as insight 
    from alerts where store_id = {store}
    LIMIT 5
    """, conn)

st.markdown("<div class='section'>🤖 AI Insights</div>", unsafe_allow_html=True)
insights = get_insights(store)
st.dataframe(insights, use_container_width=True)
 
