from pathlib import Path

DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "database": "retail_etl"
}

PROJECT_FOLDER = Path(r"C:\Users\divya\OneDrive\Desktop\Retail_ELT_Usecase")
INPUT_FILE = PROJECT_FOLDER / "Retail_Order_Lines.csv"
OUTPUT_FOLDER = PROJECT_FOLDER / "output"
