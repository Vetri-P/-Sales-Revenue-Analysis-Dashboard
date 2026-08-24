"""
Sales & Revenue Analysis Dashboard
-----------------------------------
Import sales data (CSV/Excel), track KPIs, and explore trends with
interactive charts, filters, and slicers.

Run with:  streamlit run app.py
"""

import io
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Sales & Revenue Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------
# Styling
# ---------------------------------------------------------------------
st.markdown("""
<style>
    .kpi-card {
        background: linear-gradient(135deg, #1f2937 0%, #111827 100%);
        border-radius: 14px;
        padding: 18px 20px;
        border: 1px solid #2d3748;
    }
    .kpi-label { color: #9ca3af; font-size: 0.82rem; font-weight: 600; text-transform: uppercase; letter-spacing: .04em;}
    .kpi-value { color: #f9fafb; font-size: 1.65rem; font-weight: 700; margin-top: 2px;}
    .kpi-delta-pos { color: #34d399; font-size: 0.85rem; font-weight: 600;}
    .kpi-delta-neg { color: #f87171; font-size: 0.85rem; font-weight: 600;}
    section[data-testid="stSidebar"] { background-color: #0f172a; }
    .block-container { padding-top: 1.6rem; }
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------
REQUIRED_COLS = {
    "OrderDate", "Region", "Category", "Product", "Revenue", "Quantity"
}

@st.cache_data
def load_default():
    return pd.read_csv("sales_data.csv", parse_dates=["OrderDate"])

@st.cache_data
def load_uploaded(file):
    if file.name.endswith(".csv"):
        df = pd.read_csv(file)
    else:
        df = pd.read_excel(file)
    date_col = next((c for c in df.columns if "date" in c.lower()), None)
    if date_col:
        df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
        df = df.rename(columns={date_col: "OrderDate"})
    return df

st.sidebar.title("📊 Data Source")
uploaded = st.sidebar.file_uploader("Import CSV or Excel", type=["csv", "xlsx", "xls"])

if uploaded is not None:
    try:
        df = load_uploaded(uploaded)
        st.sidebar.success(f"Loaded {len(df):,} rows from {uploaded.name}")
    except Exception as e:
        st.sidebar.error(f"Could not read file: {e}")
        df = load_default()
else:
    df = load_default()
    st.sidebar.caption("Using bundled sample dataset (sales_data.csv). Upload your own file to replace it.")

missing = REQUIRED_COLS - set(df.columns)
if missing:
    st.error(f"Uploaded file is missing required columns: {', '.join(missing)}")
    st.stop()

if "Cost" in df.columns and "Profit" not in df.columns:
    df["Profit"] = df["Revenue"] - df["Cost"]

# ---------------------------------------------------------------------
# Sidebar filters / slicers
# ---------------------------------------------------------------------
st.sidebar.divider()
st.sidebar.title("🔎 Filters")

min_date, max_date = df["OrderDate"].min(), df["OrderDate"].max()
date_range = st.sidebar.date_input(
    "Order Date Range", value=(min_date.date(), max_date.date()),
    min_value=min_date.date(), max_value=max_date.date()
)

def multiselect_filter(label, col):
    if col in df.columns:
        opts = sorted(df[col].dropna().unique().tolist())
        return st.sidebar.multiselect(label, opts, default=opts)
    return None

region_sel = multiselect_filter("Region", "Region")
category_sel = multiselect_filter("Category", "Category")
channel_sel = multiselect_filter("Channel", "Channel")
rep_sel = multiselect_filter("Sales Rep", "SalesRep")

# Apply filters
mask = pd.Series(True, index=df.index)
if isinstance(date_range, tuple) and len(date_range) == 2:
    mask &= (df["OrderDate"] >= pd.Timestamp(date_range[0])) & (df["OrderDate"] <= pd.Timestamp(date_range[1]))
if region_sel is not None:
    mask &= df["Region"].isin(region_sel)
if category_sel is not None:
    mask &= df["Category"].isin(category_sel)
if channel_sel is not None and "Channel" in df.columns:
    mask &= df["Channel"].isin(channel_sel)
if rep_sel is not None and "SalesRep" in df.columns:
    mask &= df["SalesRep"].isin(rep_sel)

fdf = df[mask].copy()

st.title("📊 Sales & Revenue Analysis Dashboard")
st.caption(f"Showing **{len(fdf):,}** of {len(df):,} records")

if fdf.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# ---------------------------------------------------------------------
# KPI row (with prior-period comparison)
# ---------------------------------------------------------------------
span_days = (fdf["OrderDate"].max() - fdf["OrderDate"].min()).days + 1
prior_start = fdf["OrderDate"].min() - pd.Timedelta(days=span_days)
prior_end = fdf["OrderDate"].min() - pd.Timedelta(days=1)
prior_df = df[(df["OrderDate"] >= prior_start) & (df["OrderDate"] <= prior_end)]

def pct_delta(cur, prev):
    if prev in (0, None) or pd.isna(prev) or prev == 0:
        return None
    return (cur - prev) / prev * 100

total_revenue = fdf["Revenue"].sum()
total_orders = fdf["OrderID"].nunique() if "OrderID" in fdf.columns else len(fdf)
total_units = fdf["Quantity"].sum()
avg_order_value = total_revenue / total_orders if total_orders else 0
total_profit = fdf["Profit"].sum() if "Profit" in fdf.columns else None

prior_revenue = prior_df["Revenue"].sum() if not prior_df.empty else None

kpis = [
    ("Total Revenue", f"₹{total_revenue:,.0f}", pct_delta(total_revenue, prior_revenue)),
    ("Total Orders", f"{total_orders:,}", None),
    ("Units Sold", f"{total_units:,.0f}", None),
    ("Avg Order Value", f"₹{avg_order_value:,.0f}", None),
]
if total_profit is not None:
    margin = (total_profit / total_revenue * 100) if total_revenue else 0
    kpis.append(("Profit Margin", f"{margin:.1f}%", None))

cols = st.columns(len(kpis))
for c, (label, value, delta) in zip(cols, kpis):
    delta_html = ""
    if delta is not None:
        cls = "kpi-delta-pos" if delta >= 0 else "kpi-delta-neg"
        arrow = "▲" if delta >= 0 else "▼"
        delta_html = f'<div class="{cls}">{arrow} {abs(delta):.1f}% vs prior period</div>'
    c.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)

st.divider()

# ---------------------------------------------------------------------
# Revenue trend
# ---------------------------------------------------------------------
left, right = st.columns([2, 1])

with left:
    st.subheader("Revenue Trend")
    granularity = st.radio("Granularity", ["Daily", "Weekly", "Monthly"], horizontal=True, index=2, label_visibility="collapsed")
    freq_map = {"Daily": "D", "Weekly": "W", "Monthly": "MS"}
    trend = fdf.set_index("OrderDate").resample(freq_map[granularity])["Revenue"].sum().reset_index()
    fig = px.area(trend, x="OrderDate", y="Revenue", markers=(granularity != "Daily"))
    fig.update_traces(line_color="#6366f1", fillcolor="rgba(99,102,241,0.25)")
    fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=340, yaxis_title="Revenue (₹)", xaxis_title=None)
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Revenue by Region")
    reg = fdf.groupby("Region", as_index=False)["Revenue"].sum().sort_values("Revenue", ascending=False)
    fig2 = px.pie(reg, names="Region", values="Revenue", hole=0.55, color_discrete_sequence=px.colors.sequential.Purples_r)
    fig2.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=340, showlegend=True)
    st.plotly_chart(fig2, use_container_width=True)

# ---------------------------------------------------------------------
# Top products & category breakdown
# ---------------------------------------------------------------------
c1, c2 = st.columns(2)

with c1:
    st.subheader("Top-Performing Products")
    top_n = st.slider("Show top N products", 5, 20, 10)
    prod = fdf.groupby("Product", as_index=False)["Revenue"].sum().sort_values("Revenue", ascending=False).head(top_n)
    fig3 = px.bar(prod, x="Revenue", y="Product", orientation="h", color="Revenue", color_continuous_scale="Bluyl")
    fig3.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=420, yaxis={'categoryorder': 'total ascending'}, coloraxis_showscale=False)
    st.plotly_chart(fig3, use_container_width=True)

with c2:
    st.subheader("Revenue by Category")
    cat = fdf.groupby("Category", as_index=False)["Revenue"].sum().sort_values("Revenue", ascending=False)
    fig4 = px.bar(cat, x="Category", y="Revenue", color="Category")
    fig4.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=420, showlegend=False)
    st.plotly_chart(fig4, use_container_width=True)

# ---------------------------------------------------------------------
# Sales rep / channel performance
# ---------------------------------------------------------------------
if "SalesRep" in fdf.columns or "Channel" in fdf.columns:
    st.subheader("Performance Breakdown")
    t1, t2 = st.columns(2)
    if "SalesRep" in fdf.columns:
        with t1:
            rep = fdf.groupby("SalesRep", as_index=False)["Revenue"].sum().sort_values("Revenue", ascending=False)
            fig5 = px.bar(rep, x="Revenue", y="SalesRep", orientation="h", color="Revenue", color_continuous_scale="Tealgrn")
            fig5.update_layout(title="Revenue by Sales Rep", margin=dict(l=10, r=10, t=40, b=10), height=380,
                                yaxis={'categoryorder': 'total ascending'}, coloraxis_showscale=False)
            st.plotly_chart(fig5, use_container_width=True)
    if "Channel" in fdf.columns:
        with t2:
            chan = fdf.groupby("Channel", as_index=False)["Revenue"].sum()
            fig6 = px.pie(chan, names="Channel", values="Revenue", hole=0.5)
            fig6.update_layout(title="Revenue by Channel", margin=dict(l=10, r=10, t=40, b=10), height=380)
            st.plotly_chart(fig6, use_container_width=True)

# ---------------------------------------------------------------------
# Raw data explorer
# ---------------------------------------------------------------------
st.divider()
with st.expander("🔍 View filtered raw data"):
    st.dataframe(fdf, use_container_width=True, height=320)
    csv_bytes = fdf.to_csv(index=False).encode("utf-8")
    st.download_button("Download filtered data as CSV", csv_bytes, "filtered_sales_data.csv", "text/csv")
