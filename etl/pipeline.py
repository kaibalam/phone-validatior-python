import os
from .extractor import read_file
from .transformer import transform_df
from .loader import load_df


def run_pipeline(
    file_path: str, country: str, output_dir: str = "data/output", save_db: bool = True
) -> dict:
    df = read_file(file_path)
    transformed = transform_df(df, country)
    os.makedirs(output_dir, exist_ok=True)
    fname = os.path.splitext(os.path.basename(file_path))[0]
    out_path = os.path.join(output_dir, f"{fname}_result_{country}.csv")
    transformed.to_csv(out_path, index=False)
    inserted = 0
    if save_db and len(transformed) > 0:
        inserted = load_df(transformed)

    return {
        "processed": len(transformed),
        "inserted": inserted,
        "invalid": (
            int((~transformed["is_valid"]).sum())
            if "is_valid" in transformed.columns
            else 0
        ),
        "output_path": out_path,
    }
