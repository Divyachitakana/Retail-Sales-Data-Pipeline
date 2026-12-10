# Retail Order Reporting Project

This project uses Python and MySQL to report retail sales from January to June 2026. The input CSV contains 50,000 order-line snapshots. A line can appear several times when its quantity or status changes. We keep its latest valid version and use that version to calculate sales.

## What you need

- Python 3.11
- MySQL Server 8.0 or later
- MySQL Workbench

## 1. Set up the project

1. Put `Retail_Order_Lines.csv` in the same folder as `main.py`.
2. Open that folder in VS Code and select **Terminal → New Terminal**.
3. Install the Python packages:

   ```bash
   py -m pip install pandas sqlalchemy mysql-connector-python
   ```

4. Open your MySQL connection in Workbench. Open `schema.sql` and execute the whole script. This creates the `retail_etl` database and its three tables. Do this once before the first run.
5. Open `config.py` and check the host, port, username and database name. The program asks for your MySQL password when it connects.

## 2. Run the pipeline twice

| Step | Command | What to enter | What happens |
|---|---|---|---|
| First run | `py main.py` | `run1` | Processes the CSV, loads MySQL and saves the first results in `outputs/run1/`. |
| Second run | `py main.py` | `run2` | Processes the same CSV again, saves the results in `outputs/run2/` and compares both runs. |

Use the same input CSV for both runs. Enter your MySQL password when prompted. There are two prompts per run because the loader writes the tables through one connection and the verification code reads them back through another.

## 3. How the code works

| File | Purpose |
|---|---|
| `config.py` | Stores the file paths and MySQL connection settings. |
| `extract.py` | Reads all CSV fields as text and assigns `source_row` before cleaning or sorting. |
| `profile_data.py` | Records file size, row count, blank fields, date formats and repeated line IDs in `outputs/data_profile.txt`. |
| `validate.py` | Checks each snapshot against the nine validation rules in order. A failed row keeps its original values and the first applicable reason. |
| `transform.py` | Selects the latest valid version of each line, completes the audit, calculates amounts and builds the monthly summary. |
| `schema.sql` | Creates the three InnoDB tables with their data types and primary keys. |
| `load.py` | Refreshes the three MySQL tables in one transaction. |
| `verify.sql` | Checks row counts, delivered units, recognized sales, the January EAST/APP group and the regional ranking. |
| `check_runs.py` | Saves the SQL results and exports all three tables in primary-key order so their contents can be compared. |
| `pipeline.py` | Calls the extract, profile, validate, transform and load functions in order. |
| `main.py` | Starts the chosen run, saves its results and compares the exports after run 2. |

## 4. Rules used in the project

- **Version selection.** For each normalized `line_id`, keep the valid row with the latest `updated_at`. If two timestamps match, keep the higher `source_row`. Send older valid versions to the audit with the reason `DUPLICATE_SUPERSEDED`.
- **Sales calculation.** Store money as integer paise. Multiply quantity by unit price, apply the discount and round half up per line. Only `DELIVERED` lines contribute recognized sales.
- **Monthly reporting.** Take the month from `order_date` and group by month, region and sales channel.
- **Database refresh.** Each run clears the previous rows and loads all three outputs in one transaction. The table definitions and primary keys are preserved. If an insert fails, the transaction rolls back.

## 5. Check the results

| Check | Expected result for the supplied CSV |
|---|---:|
| Source rows accounted for | 50,000 |
| Clean order lines | 49,000 |
| Validation failures | 400 |
| Superseded valid versions | 600 |
| Total audit rows | 1,000 |
| Monthly groups | 72 |
| Delivered lines | 36,159 |
| Delivered units | 163,075 |
| Recognized net sales | ₹14,43,15,808.63 |

Open `outputs/run2/comparison.txt`. All three tables should show `MATCH`. The comparison checks every exported value as well as the row counts.

You can also open `verify.sql` in MySQL Workbench and run the queries directly.

## 6. Business findings

NORTH had the highest recognized net sales from January to June 2026 at **₹3,66,81,004.27**.

The January EAST/APP group shows how to read the three counts. It had **705 total lines** across all statuses. Of those, **521 lines were delivered**. Their quantities added up to **2,441 delivered units** because one line can contain several units. Recognized sales for this group were **₹21,61,916.68**.

## 7. Files to submit

- All Python files and this `README.md`.
- `schema.sql` and the three final exports from `outputs/run2/`: `clean_order_lines.csv`, `row_audit.csv` and `monthly_sales.csv`.
- `outputs/data_profile.txt` and `verify.sql`.
- `outputs/run1/checks.txt`, `outputs/run2/checks.txt` and `outputs/run2/comparison.txt` as evidence from both runs.
- The short business analysis in Section 6.