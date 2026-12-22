# Business Insights Dashboard

A web app that cleans sales data, computes SQL KPIs and turns them into insights.

**Live demo:** https://business-insights-dashboard-onlj.onrender.com/
(free hosting, so the first load can be slow)

## Business problem
Which products, countries and customers drive revenue, and where should
the business focus to increase repeat sales?

## Features
- CSV upload with column checks and a data quality report
- SQL KPIs in SQLite, with interactive Chart.js charts
- Rule-based insights and recommendations
- Churn-risk model (logistic regression written in NumPy)
- Unit tests with pytest

## Architecture
```mermaid
flowchart LR
    A[Sales CSV] --> B[Cleaning - Pandas] --> C[(SQLite)]
    C --> D[KPIs, insights, churn] --> E[Flask API] --> F[Dashboard]
```

## Key insights
- The UK brings in 84.8% of revenue.
- September to November 2011 made up about 37% of revenue across 12 full months.
- 65.3% of identified customers ordered more than once.
- 257 of 4,324 customers are at high churn risk.

## Data
[Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
(UCI), 2010-2011 sheet: 541,910 raw rows, 519,787 after cleaning.

## Screenshots
![Dashboard](screenshots/dashboard.png)
![Charts](screenshots/charts.png)

## Run locally
1. `pip install -r requirements.txt openpyxl pytest`
2. Put `online_retail_II.xlsx` in a `data` folder
3. Run `python explore.py`, `python cleaning.py`, `python kpis.py`,
   `python build_demo.py`, then `python app.py`
4. Test with `python -m pytest`

## Limitations and next steps
- Churn model AUC is 0.737 (recency-only baseline: 0.692), tested on one
  holiday-season window.
- Partial cancellations are not matched to their original sales.
- Uploads need the same columns as the sample file and share one temporary
  database. Next: column mapping and separate storage per user.