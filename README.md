# Sales & Revenue Analysis Dashboard

An interactive Streamlit dashboard to analyze sales and revenue data — built for the "Sales & Revenue Analysis Dashboard" assignment (due 24 Aug 2026).

## Features
- **Import data** from CSV or Excel (or use the bundled sample dataset)
- **KPI cards**: Total Revenue, Total Orders, Units Sold, Avg Order Value, Profit Margin — with period-over-period comparison
- **Interactive charts**: revenue trend (daily/weekly/monthly), revenue by region, top-performing products, revenue by category, sales rep and channel performance
- **Filters/slicers**: date range, region, category, channel, sales rep — all in the sidebar
- Download the currently filtered data as CSV

## Files
| File | Purpose |
|---|---|
| `app.py` | The Streamlit dashboard |
| `sales_data.csv` | Sample dataset (6,000 synthetic orders, Jan 2024–Dec 2025) |
| `generate_data.py` | Script used to generate `sales_data.csv` |
| `sales_analysis.ipynb` | Exploratory data analysis notebook (KPIs, trends, correlations) |
| `requirements.txt` | Python dependencies |

## Setup (Windows / VS Code)

```bash
# 1. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the dashboard
streamlit run app.py
```

It'll open automatically at `http://localhost:8501`.

## Using your own data
Click **Import CSV or Excel** in the sidebar. Your file needs at minimum these columns:
`OrderDate, Region, Category, Product, Revenue, Quantity`

Optional columns the dashboard will pick up automatically if present: `OrderID`, `Cost` (used to compute Profit/Margin), `Channel`, `SalesRep`, `PaymentMode`.

## Dataset schema (sample data)
| Column | Description |
|---|---|
| OrderID | Unique order identifier |
| OrderDate | Date of the order |
| Region / City | Location dimensions |
| Category / Product | Product dimensions |
| SalesRep | Sales representative who closed the order |
| Channel | Online / In-Store / Marketplace |
| PaymentMode | Payment method used |
| Quantity | Units sold in the order |
| UnitPrice | Price per unit |
| DiscountPct | Discount applied (%) |
| Revenue | Net revenue after discount |
| Cost | Cost of goods sold |
| Profit | Revenue − Cost |

## Notes for the write-up
- **Learn data visualization**: Plotly charts (area, pie, horizontal bar) driven by pandas `groupby`/`resample` aggregations.
- **KPI tracking**: top-row KPI cards recompute live from whatever filters/date range are selected, with a prior-period delta.
- **Business insight generation**: the notebook (`sales_analysis.ipynb`) documents the underlying analysis — seasonality, Pareto concentration in top products/reps, and discount-vs-margin correlation — that the dashboard lets a user explore interactively.
