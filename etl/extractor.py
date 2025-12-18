import pandas as pd
from typing import Tuple
import os


def read_file(file_path: str) -> pd.DataFrame:
    if not os.path.exists(file_path):
        raise FileNotFoundError(file_path)
    if file_path.lower().endswith((".xls", ".xlsx")):
        # Try to read sheet named 'db' first (user specified the sheet 'db')
        try:
            df = pd.read_excel(file_path, sheet_name="db", engine="openpyxl")
        except Exception:
            df = pd.read_excel(file_path, engine="openpyxl")
    else:
        df = pd.read_csv(file_path)

    # Normalize column names to lowercase
    df.columns = [c.strip() for c in df.columns]
    return df
