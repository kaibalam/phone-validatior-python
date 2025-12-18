from fastapi import APIRouter, UploadFile, File, Form, Query
from typing import Optional, List
from fastapi.responses import FileResponse
from .schemas import (
    ValidationRequest,
    ValidationResponse,
    BulkLoadResponse,
    PhoneRecordOut,
    RawLoadResponse,
)
from .controllers import validate_number, handle_bulk_upload, run_pipeline_df
from .controllers import upload_raw_table, process_table_and_validate
from db import crud
from db.db_connection import get_session

router = APIRouter()


@router.post("/validate", response_model=ValidationResponse)
def api_validate(req: ValidationRequest):
    res = validate_number(req.number, req.country)
    return {
        "is_valid": res["is_valid"],
        "type": res.get("type"),
        "normalized": res.get("normalized"),
        "reason": res.get("reason"),
    }


@router.post("/validate/bulk", response_model=BulkLoadResponse)
async def api_validate_bulk(
    file: UploadFile = File(...),
    country: str = Form(...),
    save_db: bool = Form(True),
    output_dir: Optional[str] = Form(None),
):
    result = await handle_bulk_upload(
        file, country, save_db=save_db, output_dir=output_dir
    )
    return result


@router.post("/raw/upload", response_model=RawLoadResponse)
async def api_upload_raw(
    file: UploadFile = File(...),
    table_name: str = Form(...),
    if_exists: str = Form("replace"),
):
    """Upload a file and create a raw table with the given name in the database."""
    result = await upload_raw_table(file, table_name, if_exists=if_exists)
    return result


@router.get("/records", response_model=List[PhoneRecordOut])
def list_records(
    country: Optional[str] = Query(None),
    typ: Optional[str] = Query(None),
    is_valid: Optional[bool] = Query(None),
    limit: int = 100,
):
    with get_session() as session:
        recs = crud.list_records(
            session, country=country, typ=typ, is_valid=is_valid, limit=limit
        )
        return [r.to_dict() for r in recs]


@router.get("/records/{record_id}", response_model=PhoneRecordOut)
def get_record(record_id: int):
    with get_session() as session:
        r = crud.get_record(session, record_id)
        if not r:
            from fastapi import HTTPException

            raise HTTPException(status_code=404, detail="Record not found")
        return r.to_dict()


@router.post("/process/validate-table")
def api_process_table(
    table_name: str = Query(...), country: Optional[str] = Query(None)
):
    """
    Process a raw table: validate phone numbers by country and generate standardized Excel file.

    Parameters:
    - table_name: Name of the table to process (e.g., 'tabla_pruebas')
    - country: (Optional) Override country code for all rows. If not provided, uses Country column from table.

    Returns: Excel file ready for download with columns: Country, Account, Name, Customer Type, APP_DT, Ultima Compra, standardized_number
    """
    filepath, filename = process_table_and_validate(table_name, country=country)
    return FileResponse(
        filepath,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=filename,
    )


@router.get("/download/{filename}")
def download_file(filename: str):
    """Download a processed result file from data/output directory."""
    import os

    filepath = os.path.join("data/output", filename)
    if not os.path.exists(filepath):
        from fastapi import HTTPException

        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(filepath, media_type="text/csv", filename=filename)
