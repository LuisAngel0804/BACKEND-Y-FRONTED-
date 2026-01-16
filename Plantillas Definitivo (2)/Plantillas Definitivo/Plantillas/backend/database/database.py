from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from config import RESOURCES_DIR


db_dir = os.path.join(RESOURCES_DIR, "database")
os.makedirs(db_dir, exist_ok=True)

db_path = os.path.join(db_dir, "database.db")
SQLALCHEMY_DATABASE_URL = f"sqlite:///{db_path}"


engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
