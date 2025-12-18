from .models import PhoneRecord


def create_phone_record(session, data: dict):
    rec = PhoneRecord(
        original_number=data.get("original_number"),
        normalized_number=data.get("normalized_number"),
        country=data.get("country"),
        type=data.get("type"),
        is_valid=data.get("is_valid"),
        reason=data.get("reason"),
    )
    session.add(rec)
    session.flush()
    return rec


def get_record(session, record_id: int):
    return session.get(PhoneRecord, record_id)


def list_records(
    session,
    country: str = None,
    typ: str = None,
    is_valid: bool = None,
    limit: int = 100,
):
    q = session.query(PhoneRecord)
    if country:
        q = q.filter(PhoneRecord.country == country)
    if typ:
        q = q.filter(PhoneRecord.type == typ)
    if is_valid is not None:
        q = q.filter(PhoneRecord.is_valid == is_valid)
    return q.order_by(PhoneRecord.id.desc()).limit(limit).all()
