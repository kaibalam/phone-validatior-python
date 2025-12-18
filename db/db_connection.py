import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from contextlib import contextmanager
from dotenv import load_dotenv

load_dotenv()


def _build_sqlalchemy_url_from_jdbc(
    jdbc_url: str, user: str = None, password: str = None
) -> str:
    # jdbc:postgresql://host:port/dbname  -> postgresql+psycopg2://user:pass@host:port/dbname
    if jdbc_url.startswith("jdbc:"):
        jdbc_url = jdbc_url[len("jdbc:") :]
    # remove possible leading 'url='
    if jdbc_url.startswith("url="):
        jdbc_url = jdbc_url.split("=", 1)[1]
    # jdbc_url now like postgresql://host:port/db
    if jdbc_url.startswith("postgresql://"):
        base = jdbc_url[len("postgresql://") :]
        if user and password:
            return f"postgresql+psycopg2://{user}:{password}@{base}"
        else:
            return f"postgresql+psycopg2://{base}"
    return jdbc_url


DATABASE_URL = os.getenv("DATABASE_URL")
jdbc = os.getenv("JDBC_URL") or os.getenv("DB_JDBC_URL") or os.getenv("JDBC")
db_user = os.getenv("DB_USERNAME") or os.getenv("POSTGRES_USER") or os.getenv("DB_USER")
db_password = os.getenv("DB_PASSWORD") or os.getenv("POSTGRES_PASSWORD")

if not DATABASE_URL and jdbc:
    DATABASE_URL = _build_sqlalchemy_url_from_jdbc(
        jdbc, user=db_user, password=db_password
    )

if not DATABASE_URL:
    # sensible default (local dev)
    DATABASE_URL = "postgresql+psycopg2://user:password@localhost:5432/phone_db"

engine = create_engine(DATABASE_URL, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


@contextmanager
def get_session():
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
