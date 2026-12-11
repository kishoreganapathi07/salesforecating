from pathlib import Path
import pandas as pd
import streamlit as st
import runpy

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
st.set_page_config(page_title="Sales Forecasting", page_icon="📊", layout="wide")
st.markdown("""
<style>
.stApp { background: linear-gradient(145deg, #071b2e 0%, #102b43 55%, #123b48 100%); color: #f2f7fa; }
[data-testid="stHeader"] { background: rgba(7,27,46,.82); }
[data-testid="stMetric"] { background: rgba(24,59,78,.78); border: 1px solid #2d7180; padding: 16px; border-radius: 14px; }
[data-testid="stMetricLabel"] { color: #a9d8d5; }
h1, h2, h3 { color: #e6fbf6 !important; }
.stButton > button, .stDownloadButton > button { background: #18a999; color: white; border: 0; border-radius: 9px; }
</style>
""", unsafe_allow_html=True)
st.title("📊 Sales Analysis and 30-Day Forecast")
needed = [OUT / "cleaned_sales.csv", OUT / "daily_sales.csv", OUT / "next_30_days_forecast.csv"]
if not all(path.exists() for path in needed):
    with st.spinner("Preparing the sales analysis and charts..."):
        runpy.run_path(str(ROOT / "src" / "main.py"), run_name="__main__")
data = pd.read_csv(needed[0])
daily = pd.read_csv(needed[1], index_col=0, parse_dates=True)
forecast = pd.read_csv(needed[2], parse_dates=["Date"])
a, b, c = st.columns(3)
a.metric("Total sales", f"{data.Sales_Amount.sum():,.2f}")
b.metric("Transactions", f"{len(data):,}")
c.metric("Quantity sold", f"{data.Quantity_Sold.sum():,.0f}")
st.subheader("Daily sales history")
st.line_chart(daily)
st.subheader("30-day forecast")
st.line_chart(forecast.set_index("Date")["Predicted_Sales"])
st.metric("Forecast total", f"{forecast.Predicted_Sales.sum():,.2f}")
st.subheader("Sales Heatmap: Product Category × Region")
st.caption("Cell color and value show total sales for each category and region.")
heatmap = data.pivot_table(index="Product_Category", columns="Region", values="Sales_Amount", aggfunc="sum", fill_value=0)
st.dataframe(heatmap.style.format("{:,.0f}").background_gradient(cmap="YlGnBu", axis=None), use_container_width=True)
for title, filename in [("Monthly sales", "monthly_sales.png"), ("Sales by category", "category_sales.png"), ("Sales by region", "region_sales.png"), ("Forecast chart", "sales_forecast.png")]:
    image = ROOT / "outputs" / "graphs" / filename
    if image.exists():
        st.subheader(title)
        st.image(str(image), use_container_width=True)
st.subheader("Source data preview")
st.dataframe(data.head(20), use_container_width=True)
st.caption("Forecast uses recent weekday averages as a simple baseline. It is an estimate based on about six months of history.")
st.download_button("Download forecast CSV", forecast.to_csv(index=False), "next_30_days_forecast.csv", "text/csv")
