import json
import pandas as pd
from app import build_response
from kpis import DATA_DIR, DB_PATH

root = DATA_DIR.parent
(root / "demo.json").write_text(json.dumps(build_response(DB_PATH)))

raw = pd.read_csv(DATA_DIR / "sales.csv", low_memory=False)
ids = raw["Customer ID"].dropna().drop_duplicates().sample(300, random_state=42)
(root / "static").mkdir(exist_ok=True)
raw[raw["Customer ID"].isin(ids)].to_csv(root / "static" / "sample.csv", index=False)
print("Done")