from config import INPUT_FILE
from extract import extract
from profile_data import profile_data
from validate import validate
from transform import transform
from load import load


def run_pipeline():
    print("Reading", INPUT_FILE.name)
    orders = extract()
    profile_data(orders)

    print("\nChecking each order line...")
    valid, rejected = validate(orders)
    print("Valid snapshots:", len(valid))
    print("Rejected rows:", len(rejected))

    print("\nChoosing the latest versions and calculating sales...")
    clean, audit, monthly = transform(orders, valid, rejected)

    print("\nLoading the results into MySQL...")
    load(clean, audit, monthly)

    print("\nPipeline completed.")


if __name__ == "__main__":
    run_pipeline()