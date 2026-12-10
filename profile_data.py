from config import INPUT_FILE, OUTPUT_FOLDER
from extract import extract


def profile_data(orders):
    OUTPUT_FOLDER.mkdir(exist_ok=True)
    report_file = OUTPUT_FOLDER / "data_profile.txt"

    with report_file.open("w", encoding="utf-8") as report:
        print("RETAIL ORDER DATA PROFILE", file=report)
        print("File size in bytes:", INPUT_FILE.stat().st_size, file=report)
        print("Number of rows:", len(orders), file=report)

        # source_row was added by extract.py.
        original_columns = orders.drop(columns="source_row")
        print("Original columns:", len(original_columns.columns), file=report)

        print("\n1. Blank fields by column", file=report)
        for column in original_columns:
            values = orders[column]
            empty = (values == "").sum()
            spaces_only = values.str.isspace().sum()
            null_text = (values.str.strip().str.upper() == "NULL").sum()

            print(
                f"{column}: empty={empty}, spaces only={spaces_only}, "
                f"written as NULL={null_text}",
                file=report
            )

        print("\n2. Order date formats", file=report)
        dates = orders["order_date"].str.strip()
        year_first = dates.str.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
        day_first = dates.str.fullmatch(r"[0-9]{2}/[0-9]{2}/[0-9]{4}")

        print("YYYY-MM-DD:", year_first.sum(), file=report)
        print("DD/MM/YYYY:", day_first.sum(), file=report)
        print("Other or blank:", len(dates) - year_first.sum() - day_first.sum(),
              file=report)

        print("\n3. Repeated line IDs", file=report)
        line_ids = orders["line_id"].str.strip().str.upper()
        id_counts = line_ids[line_ids != ""].value_counts()
        repeated_ids = id_counts[id_counts > 1]

        print("Number of IDs that repeat:", len(repeated_ids), file=report)
        print("First five examples:", file=report)
        print(repeated_ids.head().to_string(), file=report)

    print("Profile saved to:", report_file)


if __name__ == "__main__":
    orders = extract()
    profile_data(orders)