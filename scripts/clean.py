from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
INPUT_FILE = DATA_DIR / "online_retail_II.xlsx"

# Read both yearly sheets and combine them
sheets = pd.read_excel(
    INPUT_FILE,
    sheet_name=None,
    dtype={"Invoice": str, "StockCode": str},
)
df = pd.concat(sheets.values(), ignore_index=True)
df.columns = [
    "invoice",
    "stock_code",
    "description",
    "quantity",
    "invoice_date",
    "price",
    "customer_id",
    "country",
]
print("Raw rows:", len(df))

# The two sheets overlap slightly, so remove exact duplicates
df = df.drop_duplicates()

# Keep products only (drops postage, bank charges, manual entries)
df = df[df["stock_code"].str.match(r"^\d{5}", na=False)]

# Save cancellations separately for return analysis
cancelled = df["invoice"].str.startswith("C", na=False)
returns = df[cancelled].copy()
returns["customer_id"] = returns["customer_id"].astype("Int64")
returns.to_csv(DATA_DIR / "returns.csv", index=False)

# Valid sales
sales = df[~cancelled & (df["quantity"] > 0) & (df["price"] > 0)].copy()
sales["revenue"] = sales["quantity"] * sales["price"]
sales["customer_id"] = sales["customer_id"].astype("Int64")
sales.to_csv(DATA_DIR / "sales.csv", index=False)

print("Return rows:", len(returns))
print("Clean rows:", len(sales))
print("Missing customer ID:", sales["customer_id"].isna().sum())
print("Customers:", sales["customer_id"].nunique())
print("Date range:", sales["invoice_date"].min(), "to", sales["invoice_date"].max())
print("Gross revenue:", round(sales["revenue"].sum(), 2))
