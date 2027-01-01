import pandas as pd

raw = pd.read_csv("orders_raw.csv")
stores = pd.read_csv("dark_stores.csv")

raw_rows = len(raw)

# 1. Remove exact duplicate rows
no_dups = raw.drop_duplicates().copy()
dup_removed = raw_rows - len(no_dups)

# 2. Remove test records
no_test = no_dups[no_dups["customer_id"] != "test_01"].copy()
test_removed = len(no_dups) - len(no_test)

# 3. Merge dark_stores on store_id to fix city variants & bring cluster
stores_clean = stores[["store_id", "city", "cluster"]].rename(
    columns={"city": "store_city"}
)
clean = no_test.merge(stores_clean, on="store_id", how="left")
clean["city"] = clean["store_city"]
clean = clean.drop(columns=["store_city"])

clean.to_csv("orders_clean.csv", index=False)

cancelled_cnt = int((clean["status"] == "cancelled").sum())
delivered_cnt = int((clean["status"] == "delivered").sum())

recon = pd.DataFrame(
    [
        {"metric": "raw_rows", "count": raw_rows},
        {"metric": "duplicates_removed", "count": dup_removed},
        {"metric": "test_records_removed", "count": test_removed},
        {"metric": "clean_rows", "count": len(clean)},
        {"metric": "cancelled", "count": cancelled_cnt},
        {"metric": "delivered", "count": delivered_cnt},
    ]
)
print(recon.to_string(index=False))