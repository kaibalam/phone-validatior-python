from fastapi import UploadFile, HTTPException
from typing import Optional
import pandas as pd
import io
from etl.pipeline import run_pipeline
from db import crud
from db.db_connection import get_session
from validators.selector import get_validator
from db.db_connection import engine
from sqlalchemy import text
from datetime import datetime
import os


def validate_number(number: str, country: str) -> dict:
    validator = get_validator(country)
    if validator is None:
        raise HTTPException(status_code=400, detail=f"Unsupported country: {country}")
    return validator.validate(number)


async def handle_bulk_upload(
    file: UploadFile,
    country: str,
    save_db: bool = True,
    output_dir: Optional[str] = None,
) -> dict:
    # Read upload into bytes and write to temp buffer
    contents = await file.read()
    # Try to infer file type from filename
    file_like = io.BytesIO(contents)
    # If Excel
    if file.filename.lower().endswith((".xls", ".xlsx")):
        df = pd.read_excel(file_like, engine="openpyxl")
    else:
        # assume CSV
        file_like.seek(0)
        df = pd.read_csv(file_like)

    # Save to a temporary path in memory by delegating to pipeline
    result = run_pipeline_df(df, country, save_db=save_db, output_dir=output_dir)
    return result


def run_pipeline_df(
    df: pd.DataFrame,
    country: str,
    save_db: bool = True,
    output_dir: Optional[str] = None,
) -> dict:
    # The ETL pipeline module has run_pipeline which accepts a file path; for API we use transformer and loader directly
    from etl.transformer import transform_df
    from etl.loader import load_df

    transformed = transform_df(df, country)
    inserted = 0
    if save_db:
        with get_session() as session:
            for _, row in transformed.iterrows():
                rec = dict(
                    original_number=row["original_number"],
                    normalized_number=row.get("normalized_number"),
                    country=row["country"],
                    type=row.get("type"),
                    is_valid=bool(row.get("is_valid", False)),
                    reason=row.get("reason"),
                )
                crud.create_phone_record(session, rec)
                inserted += 1

    # Optionally save output file
    output_path = None
    if output_dir:
        import os

        fname = f"result_{country}.csv"
        os.makedirs(output_dir, exist_ok=True)
        path = os.path.join(output_dir, fname)
        transformed.to_csv(path, index=False)
        output_path = path

    return {
        "processed": len(transformed),
        "inserted": inserted,
        "invalid": (
            int((~transformed["is_valid"]).sum())
            if "is_valid" in transformed.columns
            else 0
        ),
        "output_path": output_path,
    }


async def upload_raw_table(
    file: UploadFile, table_name: str, if_exists: str = "replace"
) -> dict:
    """Reads an uploaded Excel/CSV file and writes its raw contents into a DB table named `table_name`.

    - `if_exists`: behavior for existing table: 'replace'|'append'|'fail'
    """
    contents = await file.read()
    file_like = io.BytesIO(contents)
    if file.filename.lower().endswith((".xls", ".xlsx")):
        try:
            df = pd.read_excel(file_like, sheet_name="db", engine="openpyxl")
        except Exception:
            file_like.seek(0)
            df = pd.read_excel(file_like, engine="openpyxl")
    else:
        file_like.seek(0)
        df = pd.read_csv(file_like)

    # sanitize table name: allow only letters, numbers and underscore
    import re

    sanitized = re.sub(r"[^0-9a-zA-Z_]+", "_", table_name).lower()
    if sanitized[0].isdigit():
        sanitized = f"t_{sanitized}"

    # Use pandas to_sql for convenience; rely on SQLAlchemy engine configured in db/db_connection
    try:
        # Convert column names to safe SQL names (strip)
        df.columns = [c.strip() if isinstance(c, str) else c for c in df.columns]
        # Write to DB
        df.to_sql(
            sanitized, con=engine, if_exists=if_exists, index=False, method="multi"
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Error writing table: {exc}")

    return {
        "table_name": sanitized,
        "rows": len(df),
        "columns": list(df.columns),
        "message": "ok",
    }


def process_table_and_validate(table_name: str, country: str = None) -> tuple:
    """
    Reads a raw table from the database, validates Home/Mobile numbers by Country.

    If country is not provided, uses the Country column from the table.
    Returns tuple: (filepath, filename) for the generated Excel file.

    Logic:
    - Only validates Home and Mobile columns (Mobile prioritized)
    - Attempts smart normalization:
      * If number has exactly (valid_length - len(country_code)) digits, prepend country code
      * Otherwise validate as-is
    - NO zero-padding for incomplete numbers
    - Includes ALL numbers (valid and invalid) in output
    - Adds 'status' column (válido/inválido) and 'reason' column (explanation)

    Output columns: Country, Account, Name, Customer Type, APP_DT, Ultima Compra,
                    phone_source, original_number, standardized_number, status, reason
    """
    import re

    try:
        # Read the table from DB
        query = f'SELECT * FROM "{table_name}"'
        df = pd.read_sql(query, engine)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Error reading table: {exc}")

    if df.empty:
        raise HTTPException(status_code=400, detail=f"Table {table_name} is empty")

    results = []

    for _, row in df.iterrows():
        # Determine country for this row
        row_country = country or row.get("Country")
        if not row_country:
            continue

        # Get validator for this country
        validator = get_validator(row_country)
        if not validator:
            continue

        # Only check Mobile and Home columns (in priority order: Mobile first)
        phone_number = None
        phone_source = None
        for col in ["Mobile", "Home"]:
            val = row.get(col)
            if pd.notna(val) and str(val).strip() != "" and str(val).strip() != "nan":
                phone_number = str(val).strip()
                phone_source = col
                break

        if not phone_number:
            continue

        # Clean the number (remove non-digits)
        clean_number = re.sub(r"\D", "", phone_number)

        if not clean_number:
            continue

        # Get the validator's requirements
        valid_length = getattr(validator, "valid_length", None)
        country_code = getattr(validator, "country_code", None)

        # Country-specific normalization and validation
        standardized_number = None
        final_validation = None

        country_code_len = len(country_code) if country_code else 0

        # Helper: when we have a national candidate (no country code), validate it
        def validate_national(national_candidate: str):
            return validator.validate(national_candidate)

        # MX special rules: WhatsApp expects +52 1 <10-digit-national>
        if row_country and str(row_country).strip().upper() in ("MX", "MEX", "MEXICO"):
            # Candidate national number (10 digits) detection
            national = None
            # If number starts with country code
            if country_code and clean_number.startswith(country_code):
                rest = clean_number[country_code_len:]
                # If rest starts with '1' then the following should be the 10-digit national
                if rest.startswith("1") and len(rest) - 1 == getattr(
                    validator, "valid_length", 10
                ):
                    national = rest[1:]
                # If rest is 10 digits, we'll insert the '1' for WhatsApp
                elif len(rest) == getattr(validator, "valid_length", 10):
                    national = rest
            else:
                # If it's already a 10-digit national number
                if len(clean_number) == getattr(validator, "valid_length", 10):
                    national = clean_number

            if national:
                final_validation = validate_national(national)
                if final_validation.get("is_valid"):
                    # Standardized WhatsApp: +52 1 <national>
                    standardized_number = f"+{country_code}1{final_validation.get('normalized') or national}"

        # CO rules: if starts with 57, ensure we normalize to +57<national 10 digits>
        elif row_country and str(row_country).strip().upper() in (
            "CO",
            "COL",
            "COLOMBIA",
        ):
            national = None
            if country_code and clean_number.startswith(country_code):
                rest = clean_number[country_code_len:]
                if len(rest) == getattr(validator, "valid_length", 10):
                    national = rest
            else:
                if len(clean_number) == getattr(validator, "valid_length", 10):
                    national = clean_number

            if national:
                final_validation = validate_national(national)
                if final_validation.get("is_valid"):
                    standardized_number = f"+{country_code}{final_validation.get('normalized') or national}"

        # EC rules: +593 and national 9 digits starting with 9
        elif row_country and str(row_country).strip().upper() in (
            "EC",
            "ECU",
            "ECUADOR",
        ):
            national = None
            if country_code and clean_number.startswith(country_code):
                rest = clean_number[country_code_len:]
                if len(rest) == getattr(validator, "valid_length", 9):
                    national = rest
            else:
                if len(clean_number) == getattr(validator, "valid_length", 9):
                    national = clean_number

            if national:
                final_validation = validate_national(national)
                if final_validation.get("is_valid"):
                    standardized_number = f"+{country_code}{final_validation.get('normalized') or national}"

        # Generic path: try as national (no country prefix), then try stripping country code
        if final_validation is None:
            # Try as-is (national)
            candidate = clean_number
            final_validation = validate_national(candidate)
            if final_validation.get("is_valid") and country_code:
                standardized_number = (
                    f"+{country_code}{final_validation.get('normalized') or candidate}"
                )

        if final_validation is None or not final_validation.get("is_valid"):
            # Try with country code stripped (if present)
            if country_code and clean_number.startswith(country_code):
                rest = clean_number[country_code_len:]
                final_validation = validate_national(rest)
                if final_validation.get("is_valid"):
                    # For MX, ensure the '1' is present in WhatsApp format
                    if row_country and str(row_country).strip().upper() in (
                        "MX",
                        "MEX",
                        "MEXICO",
                    ):
                        standardized_number = f"+{country_code}1{final_validation.get('normalized') or rest}"
                    else:
                        standardized_number = f"+{country_code}{final_validation.get('normalized') or rest}"

        # Prepare status and reason
        is_valid = bool(final_validation and final_validation.get("is_valid"))
        reason = (
            final_validation.get("reason") if final_validation else "could not validate"
        )
        status = "válido" if is_valid else "inválido"

        # If we still don't have a standardized_number, use raw cleaned number
        if not standardized_number:
            standardized_number = clean_number

        results.append(
            {
                "Country": row.get("Country"),
                "Account": row.get("Account"),
                "Name": row.get("Name"),
                "Customer Type": row.get("Customer Type"),
                "APP_DT": row.get("APP_DT"),
                "Ultima Compra": row.get("Ultima Compra"),
                "phone_source": phone_source,
                "original_number": clean_number,
                "standardized_number": standardized_number,
                "status": status,
                "reason": reason,
            }
        )

    result_df = pd.DataFrame(results)

    # Save to Excel in data/output
    os.makedirs("data/output", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"standardized_{table_name}_{timestamp}.xlsx"
    filepath = os.path.join("data/output", filename)
    result_df.to_excel(filepath, index=False, engine="openpyxl")

    return filepath, filename
