"""Clean, summarize, chart, and forecast the supplied sales data."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "sales_data.csv"
OUT = ROOT / "outputs"
CHARTS = OUT / "graphs"


def main() -> None:
    if not DATA.exists():
        raise FileNotFoundError(f"Expected dataset at {DATA}")
    data = pd.read_csv(DATA).drop_duplicates().copy()
    data["Sale_Date"] = pd.to_datetime(data["Sale_Date"], errors="coerce")
    data["Sales_Amount"] = pd.to_numeric(data["Sales_Amount"], errors="coerce")
    data = data.dropna(subset=["Sale_Date", "Sales_Amount"]).sort_values("Sale_Date")
    OUT.mkdir(exist_ok=True)
    CHARTS.mkdir(parents=True, exist_ok=True)
    data.to_csv(OUT / "cleaned_sales.csv", index=False)
    daily = data.groupby(data.Sale_Date.dt.floor("D")).Sales_Amount.sum().asfreq("D", fill_value=0)
    monthly = daily.resample("MS").sum()
    print(f"Clean records: {len(data)}; date range: {data.Sale_Date.min().date()} to {data.Sale_Date.max().date()}")
    print(f"Total sales: {data.Sales_Amount.sum():,.2f}; quantity sold: {data.Quantity_Sold.sum():,.0f}")
    print("By product category:\n", data.groupby("Product_Category").Sales_Amount.sum().sort_values(ascending=False))
    print("By region:\n", data.groupby("Region").Sales_Amount.sum().sort_values(ascending=False))
    daily.rename("Sales").to_csv(OUT / "daily_sales.csv")
    monthly.rename("Sales").to_csv(OUT / "monthly_sales.csv")

    def save_plot(series, title, filename, kind="line"):
        fig, ax = plt.subplots(figsize=(10, 4))
        series.plot(ax=ax, kind=kind)
        ax.set(title=title, ylabel="Sales amount")
        fig.tight_layout()
        fig.savefig(CHARTS / filename, dpi=150)
        plt.close(fig)

    save_plot(daily, "Daily Sales", "daily_sales.png")
    save_plot(monthly, "Monthly Sales", "monthly_sales.png", "bar")
    for col, file, title in [("Product_Category", "category_sales.png", "Sales by Category"), ("Region", "region_sales.png", "Sales by Region")]:
        save_plot(data.groupby(col).Sales_Amount.sum().sort_values(), title, file, "barh")
    # Six months of history cannot establish yearly seasonality. Use recent weekday averages as a clear baseline.
    weekday_means = daily.tail(56).groupby(daily.tail(56).index.dayofweek).mean()
    dates = pd.date_range(daily.index.max() + pd.Timedelta(days=1), periods=30, freq="D")
    forecast = pd.DataFrame({"Date": dates, "Predicted_Sales": [max(0.0, float(weekday_means.get(day.dayofweek, daily.mean()))) for day in dates]})
    forecast.to_csv(OUT / "next_30_days_forecast.csv", index=False)
    fig, ax = plt.subplots(figsize=(10, 4))
    daily.tail(60).plot(ax=ax, label="History")
    forecast.set_index("Date").Predicted_Sales.plot(ax=ax, label="Forecast")
    ax.set(title="Sales History and 30-Day Forecast", ylabel="Sales amount")
    ax.legend(); fig.tight_layout(); fig.savefig(CHARTS / "sales_forecast.png", dpi=150); plt.close(fig)
    print(f"30-day forecast total: {forecast.Predicted_Sales.sum():,.2f}")
    print(f"Outputs saved in {OUT}")


if __name__ == "__main__":
    main()
