from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import mysql.connector
url="mysql+mysqlconnector://root:1234@localhost/ksrCare"

engine=create_engine(url=url,pool_size=10,max_overflow=15,pool_recycle=180,pool_timeout=30)
sessionx=sessionmaker(bind=engine,autoflush=True)
def get_session():
    session=sessionx()
    try:
        yield session

    finally:
        session.close()