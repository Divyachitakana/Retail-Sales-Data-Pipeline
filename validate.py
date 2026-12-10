import re
from datetime import datetime

import pandas as pd
from extract import extract


def read_date(value, formats):
    for date_format in formats:
        try:
            parsed = datetime.strptime(value, date_format)
        except ValueError:
            continue

        # Check the exact format too, including leading zeros.
        if parsed.strftime(date_format) == value:
            return parsed

    return None


def whole_number(value, minimum, maximum):
    if not re.fullmatch(r"[0-9]+", value):
        return False

    return minimum <= int(value) <= maximum


def validate(orders):
    required_fields = [
        "line_id", "order_id", "customer_id", "sku",
        "category", "payment_method", "warehouse_code"
    ]
    label_fields = required_fields + ["region", "sales_channel", "order_status"]

    valid_rows = []
    rejected_rows = []

    for original in orders.to_dict("records"):
        # Clean a copy so the audit can keep the original values.
        row = original.copy()

        for column in row:
            if column != "source_row":
                row[column] = row[column].strip()

        for column in label_fields:
            row[column] = row[column].upper()

        if row["discount_pct"] == "":
            row["discount_pct"] = "0"

        order_date = read_date(row["order_date"], ["%Y-%m-%d", "%d/%m/%Y"])
        updated_at = read_date(row["updated_at"], ["%Y-%m-%dT%H:%M:%S"])
        price = row["unit_price"]

        if any(row[field] == "" for field in required_fields):
            reason = "MISSING_REQUIRED"
        elif order_date is None:
            reason = "INVALID_ORDER_DATE"
        elif updated_at is None:
            reason = "INVALID_UPDATED_AT"
        elif not whole_number(row["quantity"], 1, 100):
            reason = "INVALID_QUANTITY"
        elif not re.fullmatch(r"[0-9]{1,7}\.[0-9]{2}", price):
            reason = "INVALID_PRICE"
        elif int(price.replace(".", "")) == 0:
            reason = "INVALID_PRICE"
        elif not whole_number(row["discount_pct"], 0, 100):
            reason = "INVALID_DISCOUNT"
        elif row["region"] not in ["EAST", "NORTH", "SOUTH", "WEST"]:
            reason = "INVALID_REGION"
        elif row["sales_channel"] not in ["APP", "STORE", "WEB"]:
            reason = "INVALID_SALES_CHANNEL"
        elif row["order_status"] not in ["DELIVERED", "SHIPPED", "CANCELLED", "RETURNED"]:
            reason = "INVALID_ORDER_STATUS"
        else:
            row["order_date"] = order_date.date()
            row["updated_at"] = updated_at
            row["quantity"] = int(row["quantity"])
            row["discount_pct"] = int(row["discount_pct"])
            valid_rows.append(row)
            continue

        original["reason"] = reason
        rejected_rows.append(original)

    valid = pd.DataFrame(valid_rows, columns=orders.columns)
    rejected = pd.DataFrame(rejected_rows, columns=[*orders.columns, "reason"])

    return valid, rejected


if __name__ == "__main__":
    orders = extract()
    valid, rejected = validate(orders)

    print("Valid snapshots:", len(valid))
    print("Rejected rows:", len(rejected))
    print("\nRejected rows by reason:")
    print(rejected["reason"].value_counts())