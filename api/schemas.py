from pydantic import BaseModel, Field
from typing import Optional, List


class PhoneRecordIn(BaseModel):
    number: str = Field(..., example="55123456")
    country: str = Field(..., example="GT")


class PhoneRecordOut(BaseModel):
    id: int
    original_number: str
    normalized_number: Optional[str]
    country: str
    type: Optional[str]
    is_valid: bool
    reason: Optional[str]
    created_at: Optional[str]


class ValidationRequest(BaseModel):
    number: str
    country: str


class ValidationResponse(BaseModel):
    is_valid: bool
    type: Optional[str]
    normalized: Optional[str]
    reason: Optional[str]


class BulkLoadResponse(BaseModel):
    processed: int
    inserted: int
    invalid: int
    output_path: Optional[str]


class RawLoadResponse(BaseModel):
    table_name: str
    rows: int
    columns: List[str]
    message: Optional[str]


class ProcessTableResponse(BaseModel):
    processed: int
    validated: int
    filename: str
    filepath: str
