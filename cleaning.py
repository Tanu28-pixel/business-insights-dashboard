from pathlib import Path
import pandas as pd

def clean_data(df):
    report = {"rows_before": len(df)}
    df = df.copy()

    def keep(mask, label):
        report[label] = int((~mask).sum())
        return df[mask]

    # Fix data types (bad values become empty)
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df["Price"] = pd.to_numeric(df["Price"], errors="coerce")
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    df["Invoice"] = df["Invoice"].astype(str)
    df["StockCode"] = df["StockCode"].astype(str)

    df = keep(~df.duplicated(), "duplicates_removed")
    df = keep(df["InvoiceDate"].notna(), "bad_dates_removed")

    # Remove original sales that were later cancelled
    keys = ["Customer ID", "StockCode", "Price", "qty"]
    known = df[df["Customer ID"].notna()]
    is_cancel = known["Invoice"].str.startswith("C")

    cancels = known[is_cancel].assign(qty=-known["Quantity"])
    sales = known[~is_cancel].assign(qty=known["Quantity"])
    sales["row_id"] = sales.index

    pairs = pd.merge_asof(
        cancels.sort_values("InvoiceDate"),
        sales.sort_values("InvoiceDate")[keys + ["InvoiceDate", "row_id"]],
        on="InvoiceDate", by=keys, direction="backward")
    matched = pairs["row_id"].dropna()
    df = keep(~df.index.isin(matched), "cancelled_originals_removed")

    df = keep(~df["Invoice"].str.startswith("C"), "cancelled_removed")
    df = keep((df["Quantity"] > 0) & (df["Price"] > 0), "invalid_qty_price_removed")
    df = keep(df["StockCode"].str.match(r"\d{5}"), "non_product_removed")

    report["missing_customer_id"] = int(df["Customer ID"].isna().sum())
    df["Description"] = df["Description"].fillna("Unknown").astype(str).str.strip()
    df["Revenue"] = df["Quantity"] * df["Price"]

    report["rows_after"] = len(df)
    return df, report

if __name__ == "__main__":
    data_dir = Path(__file__).resolve().parent / "data"
    raw = pd.read_csv(data_dir / "sales.csv", low_memory=False)
    cleaned, report = clean_data(raw)
    cleaned.to_csv(data_dir / "sales_clean.csv", index=False)

    for name, value in report.items():
        print(f"{name}: {value}")