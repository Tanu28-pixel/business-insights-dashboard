import numpy as np
import pandas as pd
import pytest
from churn import auc_score
from cleaning import clean_data
from insights import build_insights
from kpis import load_database, get_kpis

def sample_data():
    columns = ["Invoice", "StockCode", "Description", "Quantity",
               "InvoiceDate", "Price", "Customer ID", "Country"]
    good = ["1001", "85123", "Heart", 6, "2011-01-05", 2.5, 1, "United Kingdom"]
    rows = [
        good,
        good,  # duplicate
        ["1002", "22423", "Cakestand", 2, "2011-01-06", 10.0, 2, "United Kingdom"],
        ["C1003", "22423", "Cakestand", -2, "2011-01-07", 10.0, 2, "United Kingdom"],
        ["1004", "POST", "Postage", 1, "2011-01-08", 18.0, 3, "France"],
        ["1005", "85123", "Heart", 0, "2011-01-09", 2.5, 3, "France"],
        ["1006", "85123", None, 4, "2011-02-10", 2.5, None, "France"],
    ]
    return pd.DataFrame(rows, columns=columns)

@pytest.fixture
def kpis(tmp_path):
    cleaned, _ = clean_data(sample_data())
    db = tmp_path / "test.db"
    load_database(cleaned, db)
    return get_kpis(db)

def test_cleaning():
    cleaned, report = clean_data(sample_data())
    assert report["duplicates_removed"] == 1
    assert report["cancelled_originals_removed"] == 1
    assert report["cancelled_removed"] == 1
    assert report["invalid_qty_price_removed"] == 1
    assert report["non_product_removed"] == 1
    assert report["rows_after"] == 2
    assert cleaned["Revenue"].sum() == 25

def test_kpis(kpis):
    summary = kpis["summary"].iloc[0]
    assert summary["total_revenue"] == 25
    assert summary["orders"] == 2
    assert summary["customers"] == 1
    assert kpis["top_countries"].iloc[0]["share_pct"] == 60.0

def test_insights(kpis):
    data = {name: table.to_dict(orient="records") for name, table in kpis.items()}
    result = build_insights(data)
    assert "United Kingdom" in result["findings"][0]

def test_auc_perfect_ranking():
    y = np.array([0, 0, 1, 1])
    assert auc_score(y, [0.1, 0.2, 0.8, 0.9]) == 1.0