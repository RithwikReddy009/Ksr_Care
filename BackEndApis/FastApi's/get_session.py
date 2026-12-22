import os
from pathlib import Path
from urllib.parse import quote_plus

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
load_dotenv(Path(__file__).resolve().parents[2] / ".env")
load_dotenv(Path(__file__).resolve().parents[1] / "FastApi's" / ".env")

database_user=os.getenv("DATABASE_USER","root")
database_password=os.getenv("DATABASE_PASSWORD","")
database_host=os.getenv("DATABASE_HOST","localhost")
database_port=os.getenv("DATABASE_PORT","3306")
database_name=os.getenv("DATABASE_NAME","ksrCare")

url=(
    f"mysql+mysqlconnector://{quote_plus(database_user)}:"
    f"{quote_plus(database_password)}@{database_host}:{database_port}/{database_name}"
)

engine=create_engine(url=url,pool_size=10,max_overflow=15,pool_recycle=180,pool_timeout=30)
sessionx=sessionmaker(bind=engine,autoflush=True)
def get_session():
    session=sessionx()
    try:
        yield session

    finally:
        session.close()