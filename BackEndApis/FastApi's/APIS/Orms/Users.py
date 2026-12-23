
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import (
    String, Integer, Column, Enum, Boolean, Time, Date, DateTime,
    UniqueConstraint, ForeignKey,
)

from ...get_session import engine
class Base(DeclarativeBase):
    pass



class users(Base):
    __tablename__ ="users"
    __table_args__=(UniqueConstraint("email",name="uq_users_email"),)
    id=Column(Integer,primary_key=True ,nullable=False)
    Name=Column(String(50),nullable=False)
    UserName=Column(String(60),nullable=False,unique=True)
    email=Column(String(254),nullable=True)
    password_hash=Column(String(200),nullable=False)
    role=Column(Enum('patient','doctor','admin'),nullable=False)



class areas(Base):
    __tablename__ ="areas"
    id=Column(Integer,primary_key=True)
    areaname=Column(String(60),nullable=False,unique=True)

class doctors(Base):
    __tablename__="doctors"
    id=Column(Integer,primary_key=True)
    user_id=Column(Integer,ForeignKey("users.id",ondelete="CASCADE"),unique=True,nullable=False)
    name=Column(String(60),nullable=False)
    specialty=Column(String(60),nullable=False)
    is_active=Column(Boolean)
    location=Column(String(60),nullable=False)

class working_hours(Base):
    __tablename__ ="working_hours"
    id=Column(Integer,primary_key=True,autoincrement=True)
    doctor_id=Column(Integer,ForeignKey("doctors.id",ondelete="CASCADE"),nullable=False)
    area_id=Column(Integer,ForeignKey("areas.id",ondelete="SET NULL"))
    work_date=Column(Date,nullable=False)
    start_time=Column(Time,nullable=False)
    end_time=Column(Time,nullable=False)

class patients(Base):
    __tablename__="patients"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id=Column(Integer,ForeignKey("users.id",ondelete="CASCADE"),unique=True,nullable=False)
    name=Column(String(60),nullable=False)

class doctor_areas(Base):
    __tablename__="doctor_areas"
    doctor_id=Column(Integer,ForeignKey("doctors.id",ondelete="CASCADE"),primary_key=True)
    area_id=Column(Integer,ForeignKey("areas.id",ondelete="CASCADE"),primary_key=True)


class appointments(Base):
    __tablename__="appointments"
    __table_args__=(UniqueConstraint("doctor_id","starts_at",name="uq_doctor_appointment_slot"),)
    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_id=Column(Integer,ForeignKey("patients.id",ondelete="CASCADE"),nullable=False)
    doctor_id=Column(Integer,ForeignKey("doctors.id",ondelete="RESTRICT"),nullable=False)
    starts_at=Column(DateTime,nullable=False)
    reason=Column(String(500),nullable=False,default="")

