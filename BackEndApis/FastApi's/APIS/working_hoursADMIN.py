from fastapi import APIRouter, Depends
from pydantic import BaseModel
from ..get_session import get_session
from .DefaultServiceClasses.ServiceClass import DefaultService
from .Orms.Users import working_hours
from datetime import date,time
from pydantic import Field
from .get_cur_time import get_time_onehour_later,get_current_time
from .Security.JwtAuth import checkrole
from .Security.JwtAuth import get_cur_user
from .Orms.Users import users, doctors
from fastapi import HTTPException
from sqlalchemy import select

workingHoursService=DefaultService(working_hours)

WorkingHoursAdminRouter=APIRouter(tags=["/workingHoursAdmin"],prefix="/workingHours",dependencies=[Depends(checkrole("admin"))])
WorkingHoursDoctorRouter=APIRouter(tags=["/workingHoursDoctor"],prefix="/doctorsworkinghours",dependencies=[Depends(checkrole("doctor"))])

#BASEMODELSS

class createWorkingHoursModel(BaseModel):
    doctor_id:int
    area_id:int | None=None
    work_date:date=Field(default_factory=date.today)
    start_time:time=Field(default_factory=get_current_time)
    end_time:time=Field(default_factory=get_time_onehour_later)

class get_WorkingHoursModel(BaseModel):
    id:int
    doctor_id: int
    area_id: int | None=None
    work_date: date
    start_time: time
    end_time: time



@WorkingHoursAdminRouter.get("/getworkingHoursAdmin",response_model=list[get_WorkingHoursModel])
def getworkingHours(session=Depends(get_session)):
    return workingHoursService.get_data(session=session)
@WorkingHoursAdminRouter.post("/add_workinghours_asAdmin")
def create_working_hours(data:createWorkingHoursModel,session=Depends(get_session)):
    if data.end_time<=data.start_time:
        raise HTTPException(400,"END TIME MUST BE AFTER START TIME")
    return workingHoursService.add_date(data=data,session=session)


class doctor_addselfRoutine(BaseModel):
    area_id:int | None=None
    work_date:date=Field(default_factory=date.today)
    start_time:time=Field(default_factory=get_current_time)
    end_time:time=Field(default_factory=get_time_onehour_later)

@WorkingHoursDoctorRouter.post("/add_workinghours_doctor")
def add_workinghours_doctor(
    data:doctor_addselfRoutine,
    session=Depends(get_session),
    username=Depends(get_cur_user),
):
    if data.end_time<=data.start_time:
        raise HTTPException(400,"END TIME MUST BE AFTER START TIME")
    user_id=session.scalar(select(users.id).where(users.UserName==username))
    doctor=session.scalar(select(doctors).where(doctors.user_id==user_id))
    if doctor is None:
        raise HTTPException(404,"DOCTOR PROFILE NOT FOUND")
    existing=session.scalar(
        select(working_hours).where(
            working_hours.doctor_id==doctor.id,
            working_hours.work_date==data.work_date,
        )
    )
    if existing is not None:
        existing.area_id=data.area_id
        existing.start_time=data.start_time
        existing.end_time=data.end_time
        session.commit()
        return "WORKING HOURS UPDATED"

    row=working_hours(
        doctor_id=doctor.id,
        area_id=data.area_id,
        work_date=data.work_date,
        start_time=data.start_time,
        end_time=data.end_time,
    )
    session.add(row)
    session.commit()
    return "WORKING HOURS ADDED"

