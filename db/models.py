from sqlalchemy.orm import declarative_base
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    Text,
    TIMESTAMP,
)

Base = declarative_base()


class PhoneRecord(Base):
    __tablename__ = "phone_records"
    id = Column(Integer, primary_key=True, index=True)

    country = Column(String(5))
    account = Column(String(100))
    name = Column(String(200))
    first_name = Column(String(200))
    customer_type = Column(String(100))
    app_dt = Column(TIMESTAMP)
    ultima_compra = Column(TIMESTAMP)
    fax = Column(String(50))
    home = Column(String(50))
    mobile = Column(String(50))
    office = Column(String(50))
    other = Column(String(50))
    count = Column(Integer)
    cuenta_digitos = Column(Integer)
    campo_mobile = Column(String(50))
    nombre_field = Column(String(200))
    campo_home = Column(String(50))
    mobile_whatsapp = Column(String(50))

    original_number = Column(String(50))
    normalized_number = Column(String(50))
    type = Column(String(20))
    is_valid = Column(Boolean)
    reason = Column(Text)
    created_at = Column(TIMESTAMP)

    def to_dict(self):
        return {
            "id": self.id,
            "country": self.country,
            "account": self.account,
            "name": self.name,
            "first_name": self.first_name,
            "customer_type": self.customer_type,
            "app_dt": self.app_dt.isoformat() if self.app_dt is not None else None,
            "ultima_compra": (
                self.ultima_compra.isoformat()
                if self.ultima_compra is not None
                else None
            ),
            "fax": self.fax,
            "home": self.home,
            "mobile": self.mobile,
            "office": self.office,
            "other": self.other,
            "count": self.count,
            "cuenta_digitos": self.cuenta_digitos,
            "campo_mobile": self.campo_mobile,
            "nombre_field": self.nombre_field,
            "campo_home": self.campo_home,
            "mobile_whatsapp": self.mobile_whatsapp,
            "original_number": self.original_number,
            "normalized_number": self.normalized_number,
            "type": self.type,
            "is_valid": bool(self.is_valid) if self.is_valid is not None else None,
            "reason": self.reason,
            "created_at": (
                self.created_at.isoformat() if self.created_at is not None else None
            ),
        }
