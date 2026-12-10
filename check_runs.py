import csv
from filecmp import cmp
from getpass import getpass

import mysql.connector

from config import DB_CONFIG, OUTPUT_FOLDER, PROJECT_FOLDER


# Each table is exported in primary-key order.
TABLES = {
    "clean_order_lines": "line_id",
    "row_audit": "source_row",
    "monthly_sales": "order_month, region, sales_channel"
}


def save_run(run_name):
    folder = OUTPUT_FOLDER / run_name
    folder.mkdir(parents=True, exist_ok=True)

    password = getpass("Enter your MySQL password: ")
    connection = mysql.connector.connect(**DB_CONFIG, password=password)
    cursor = connection.cursor()

    try:
        # Save the results of the checks from File 8.
        sql_file = PROJECT_FOLDER / "verify.sql"
        queries = sql_file.read_text(encoding="utf-8-sig").split(";")

        with (folder / "checks.txt").open("w", encoding="utf-8") as report:
            for query in queries:
                if query.strip():
                    cursor.execute(query)

                    if cursor.with_rows:
                        print("\t".join(cursor.column_names), file=report)
                        for row in cursor:
                            print(*row, sep="\t", file=report)
                        print(file=report)

        # Save all columns so we can compare individual values too.
        for table, key in TABLES.items():
            cursor.execute(f"SELECT * FROM {table} ORDER BY {key}")

            with (folder / f"{table}.csv").open(
                "w", newline="", encoding="utf-8"
            ) as file:
                writer = csv.writer(file)
                writer.writerow(cursor.column_names)
                writer.writerows(cursor)

        print("Saved results in:", folder)

    finally:
        cursor.close()
        connection.close()


def compare_runs():
    first = OUTPUT_FOLDER / "run1"
    second = OUTPUT_FOLDER / "run2"

    with (second / "comparison.txt").open("w", encoding="utf-8") as report:
        for table in TABLES:
            filename = f"{table}.csv"
            same = cmp(first / filename, second / filename, shallow=False)

            result = "MATCH" if same else "DIFFERENT"
            print(table, result)
            print(table, result, file=report)


if __name__ == "__main__":
    run_name = input("Which run are you saving? Type run1 or run2: ").strip()

    if run_name == "run1":
        save_run("run1")
    elif run_name == "run2":
        first_run = OUTPUT_FOLDER / "run1"
        if all((first_run / f"{table}.csv").exists() for table in TABLES):
            save_run("run2")
            compare_runs()
        else:
            print("Save run1 first so there is a complete first run to compare.")
    else:
        print("Please type run1 or run2.")