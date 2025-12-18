import os
import pandas as pd


def ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)


def save_df(df: pd.DataFrame, path: str):
    ensure_dir(os.path.dirname(path) or ".")
    if path.lower().endswith((".xls", ".xlsx")):
        df.to_excel(path, index=False)
    else:
        df.to_csv(path, index=False)
