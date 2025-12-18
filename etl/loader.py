from db.db_connection import get_session
from db import crud


def load_df(df, commit_each: bool = False):
    inserted = 0
    with get_session() as session:
        for _, row in df.iterrows():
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
            if commit_each:
                session.commit()
    return inserted
