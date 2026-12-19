

from rich import pretty
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import String, Integer, Column, Enum, Boolean,Time,Date,DateTime

from ...get_session import engine
class Base(DeclarativeBase):
    pass



class users(Base):
    __tablename__ ="users"
    id=Column(Integer,primary_key=True ,nullable=False)
    Name=Column(String(50),nullable=False)
    UserName=Column(String(60),nullable=False,unique=True)
    password_hash=Column(String(200),nullable=False)
    role=Column(Enum('patient','doctor','admin'),nullable=False)



class areas(Base):
    __tablename__ ="areas"
    id=Column(Integer,primary_key=True)
    areaname=Column(String(60))

class doctors(Base):
    __tablename__="doctors"
    id=Column(Integer,primary_key=True)
    user_id=Column(Integer,unique=True,nullable=False)
    name=Column(String(60),nullable=False)
    specialty=Column(String(60),nullable=False)
    is_active=Column(Boolean)
    location=Column(String(60),nullable=False)

class working_hours(Base):
    __tablename__ ="working_hours"
    id=Column(Integer,primary_key=True,autoincrement=True)
    doctor_id=Column(Integer)
    area_id=Column(Integer)
    work_date=Column(Date)
    start_time=Column(Time)
    end_time=Column(Time)

class patients(Base):
    __tablename__="patients"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id=Column(Integer)
    name=Column(String(60))

class doctor_areas(Base):
    __tablename__="doctor_areas"
    doctor_id=Column(Integer, primary_key=True)
    area_id=Column(Integer, primary_key=True)


class appointments(Base):
    __tablename__="appointments"
    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id=Column(Integer)
    doctor_id=Column(Integer)
    starts_at=Column(DateTime)





Base.metadata.create_all(bind=engine)

