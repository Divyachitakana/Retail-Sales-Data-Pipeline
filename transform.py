import pandas as pd

from extract import extract
from validate import validate


def transform(orders, valid, rejected):
    # 1. Keep the latest valid snapshot for each line.
    # If two updates have the same time, the higher source_row wins.
    latest_first = valid.sort_values(
        by=["updated_at", "source_row"],
        ascending=[False, False]
    )

    older_version = latest_first.duplicated("line_id", keep="first")
    clean = latest_first.loc[~older_version].copy()

    # 2. Add the older versions to the audit using their original CSV values.
    older_row_numbers = latest_first.loc[older_version, "source_row"]
    older_rows = orders[orders["source_row"].isin(older_row_numbers)].copy()
    older_rows["reason"] = "DUPLICATE_SUPERSEDED"

    audit = pd.concat([rejected, older_rows], ignore_index=True)
    audit = audit.sort_values("source_row")

    # 3. Calculate the amounts in paise. For example, "100.01" becomes 10001.
    price = clean.pop("unit_price")
    clean["unit_price_paise"] = price.str.replace(".", "", regex=False).astype("int64")
    clean["gross_paise"] = clean["quantity"] * clean["unit_price_paise"]

    discounted_amount = clean["gross_paise"] * (100 - clean["discount_pct"])
    clean["net_paise"] = (discounted_amount + 50) // 100

    delivered = clean["order_status"] == "DELIVERED"
    clean["recognized_sales_paise"] = clean["net_paise"].where(delivered, 0)

    # 4. Summarize sales by the month the order was placed.
    clean["order_month"] = clean["order_date"].astype(str).str[:7]
    report = clean.copy()
    report["delivered_line"] = delivered.astype(int)
    report["delivered_quantity"] = report["quantity"].where(delivered, 0)

    monthly = report.groupby(
        ["order_month", "region", "sales_channel"], as_index=False
    ).agg(
        line_count=("line_id", "count"),
        delivered_lines=("delivered_line", "sum"),
        delivered_units=("delivered_quantity", "sum"),
        net_sales_paise=("recognized_sales_paise", "sum")
    )

    return clean, audit, monthly


if __name__ == "__main__":
    orders = extract()
    valid, rejected = validate(orders)
    clean, audit, monthly = transform(orders, valid, rejected)

    print("Clean order lines:", len(clean))
    print("Audit rows:", len(audit))
    print("Monthly groups:", len(monthly))

    january_east_app = monthly[
        (monthly["order_month"] == "2026-01")
        & (monthly["region"] == "EAST")
        & (monthly["sales_channel"] == "APP")
    ]
    print("\nJanuary | EAST | APP")
    print(january_east_app.to_string(index=False))