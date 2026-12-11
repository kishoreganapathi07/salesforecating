# Sales Forecasting

A Python project for exploring sales data, creating visualizations, and building a sales forecast.

## Project layout

- `data/`: source Excel or CSV data (kept out of Git by default)
- `notebooks/`: optional exploratory notebooks
- `src/`: reusable Python scripts
- `outputs/graphs/`: generated charts

## Setup

1. Create and activate a virtual environment: `python -m venv .venv`
2. Install dependencies: `pip install -r requirements.txt`
3. Put your sales spreadsheet in `data/` and update the input filename in `src/main.py`.
4. Run: `python src/main.py`

The forecast approach should be selected after checking the date frequency and columns in the spreadsheet.
