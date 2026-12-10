from config import OUTPUT_FOLDER
from pipeline import run_pipeline
from check_runs import TABLES, save_run, compare_runs


def main():
    run = input("Enter run1 or run2: ").strip().lower()

    if run not in ["run1", "run2"]:
        print("Please enter run1 or run2.")
        return

    if run == "run2":
        first_run = OUTPUT_FOLDER / "run1"
        for table in TABLES:
            if not (first_run / f"{table}.csv").is_file():
                print("Complete run1 first. Its table exports are needed for comparison.")
                return

    run_pipeline()
    save_run(run)

    if run == "run2":
        compare_runs()


if __name__ == "__main__":
    main()