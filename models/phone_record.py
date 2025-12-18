from pydantic import BaseModel
from typing import Optional


class PhoneRecord(BaseModel):
    id: Optional[int]
    original_number: str
    normalized_number: Optional[str]
    country: str
    type: Optional[str]
    is_valid: bool
    reason: Optional[str]
    created_at: Optional[str]
