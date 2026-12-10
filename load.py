from getpass import getpass

from sqlalchemy import URL, create_engine, text

from config import DB_CONFIG


def load(clean, audit, monthly):
    password = getpass("Enter your MySQL password: ")

    connection_url = URL.create(
        "mysql+mysqlconnector",
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        username=DB_CONFIG["user"],
        password=password,
        database=DB_CONFIG["database"]
    )

    engine = create_engine(connection_url)

    try:
        with engine.begin() as connection:
            # Clear the previous run so the same rows aren't counted twice.
            connection.execute(text("DELETE FROM monthly_sales"))
            connection.execute(text("DELETE FROM row_audit"))
            connection.execute(text("DELETE FROM clean_order_lines"))

            # The tables and their primary keys already exist in MySQL.
            clean.to_sql(
                "clean_order_lines", connection,
                if_exists="append", index=False, chunksize=1000
            )
            audit.to_sql(
                "row_audit", connection,
                if_exists="append", index=False, chunksize=1000
            )
            monthly.to_sql(
                "monthly_sales", connection,
                if_exists="append", index=False, chunksize=1000
            )

        print("Loaded into MySQL:")
        print("Clean order lines:", len(clean))
        print("Audit rows:", len(audit))
        print("Monthly groups:", len(monthly))

    finally:
        engine.dispose()


if __name__ == "__main__":
    from extract import extract
    from validate import validate
    from transform import transform

    orders = extract()
    valid, rejected = validate(orders)
    clean, audit, monthly = transform(orders, valid, rejected)
    load(clean, audit, monthly)