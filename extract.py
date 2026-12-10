import pandas as pd
from config import INPUT_FILE


def extract():
    orders = pd.read_csv(INPUT_FILE, dtype=str, keep_default_na=False)

    # Row 1 is the first data record after the header.
    orders.insert(0, "source_row", range(1, len(orders) + 1))

    print("Rows extracted:", len(orders))
    return orders


if __name__ == "__main__":
    orders = extract()
    print(orders[["source_row", "line_id", "order_date"]].head())