from pathlib import Path
import pandas as pd

# Finds the data folder next to this script
DATA_DIR = Path(__file__).resolve().parent / "data"

# Using one year (second sheet) to keep the app light
df = pd.read_excel(DATA_DIR / "online_retail_II.xlsx", sheet_name="Year 2010-2011")
df.to_csv(DATA_DIR / "sales.csv", index=False)

print("Shape:", df.shape)
print("\nColumn types:\n", df.dtypes)
print("\nMissing values:\n", df.isna().sum())
print("\nDuplicate rows:", df.duplicated().sum())
print("\nCancelled rows:", df["Invoice"].astype(str).str.startswith("C").sum())
print("Quantity <= 0:", (df["Quantity"] <= 0).sum())
print("Price <= 0:", (df["Price"] <= 0).sum())
print("\nDate range:", df["InvoiceDate"].min(), "to", df["InvoiceDate"].max())