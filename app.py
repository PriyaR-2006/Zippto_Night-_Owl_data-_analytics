import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Zippto Night Owl", layout="wide")
st.title("Zippto Night Owl: late-night unit economics")


@st.cache_data
def load():
    return pd.read_parquet("app_data/orders.parquet")


df = load()

st.sidebar.header("Filters")
if st.sidebar.checkbox("Since night launch only (28 Sep)", value=True):
    df = df[df.since_launch]
for label, col in [("City", "city"), ("Hour band", "hour_band"),
                   ("Week starting", "week"), ("Experiment group", "experiment_group")]:
    chosen = st.sidebar.multiselect(label, sorted(df[col].dropna().unique()))
    if chosen:
        df = df[df[col].isin(chosen)]

if df.empty:
    st.warning("No orders match these filters.")
    st.stop()

per_customer = df.groupby("customer_id").size()
kpis = st.columns(6)
kpis[0].metric("Orders", f"{len(df):,}")
kpis[1].metric("GMV", f"₹{df.gmv.sum() / 1e7:.2f} cr")
kpis[2].metric("AOV", f"₹{df.gmv.mean():.2f}")
kpis[3].metric("Margin / order", f"₹{df.margin.mean():.2f}")
kpis[4].metric("Repeat rate", f"{100 * (per_customer >= 2).mean():.2f}%")
kpis[5].metric("On-time", f"{100 * df.on_time.mean():.2f}%")
st.caption("Repeat rate: share of customers in this selection with 2 or more orders. "
           "Margin includes night store cost and does not deduct refunds.")


def summary(data, by):
    t = data.groupby(by).agg(orders=("order_id", "size"), gmv=("gmv", "sum"),
                             aov=("gmv", "mean"), margin_per_order=("margin", "mean"),
                             on_time_pct=("on_time", "mean"))
    t["on_time_pct"] *= 100
    return t.round(2).reset_index()


weekly = summary(df, "week")
left, right = st.columns(2)
left.plotly_chart(px.bar(weekly, x="week", y="orders", title="Orders by week").update_xaxes(type="category"))
right.plotly_chart(px.line(weekly, x="week", y="margin_per_order",
                           title="Margin per order by week", markers=True).update_xaxes(type="category").update_yaxes(rangemode="tozero"))

st.subheader("Margin per order by hour band and city (₹)")
st.dataframe(df.pivot_table(index="hour_band", columns="city",
                            values="margin", aggfunc="mean").round(2))

st.subheader("Drill-down: city → store → orders")
city = st.selectbox("Pick a city", sorted(df.city.unique()))
in_city = df[df.city == city]
st.dataframe(summary(in_city, "store_id"), hide_index=True)
store = st.selectbox("Pick a store", sorted(in_city.store_id.unique()))
cols = ["order_id", "created_at", "hour_band", "experiment_group", "gmv", "margin", "on_time"]
st.dataframe(in_city[in_city.store_id == store][cols].head(1000), hide_index=True)
st.caption("Showing up to 1,000 orders.")

