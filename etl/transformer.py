from validators.selector import get_validator
import pandas as pd


def transform_df(df: pd.DataFrame, country: str) -> pd.DataFrame:
    # Expect a column named 'number' or similar; try to find first column with digits
    if "number" in df.columns:
        src_col = "number"
    else:
        src_col = df.columns[0]

    rows = []
    validator = get_validator(country)
    if validator is None:
        raise ValueError(f"Unsupported country: {country}")

    for _, r in df.iterrows():
        original = str(r.get(src_col, "") or "")
        res = validator.validate(original)
        rows.append(
            {
                "original_number": original,
                "normalized_number": res.get("normalized"),
                "country": country.upper(),
                "type": res.get("type"),
                "is_valid": bool(res.get("is_valid", False)),
                "reason": res.get("reason"),
            }
        )

    return pd.DataFrame(rows)
