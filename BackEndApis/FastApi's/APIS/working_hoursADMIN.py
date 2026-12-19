from anyio import current_time
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from ..get_session import get_session
from .DefaultServiceClasses.ServiceClass import DefaultService
from .Orms.Users import working_hours
from datetime import date,time
from pydantic import Field
from .get_cur_time import get_time_onehour_later,get_current_time
from .Security.JwtAuth import checkrole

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
    return workingHoursService.add_date(data=data,session=session)


class doctor_addselfRoutine(BaseModel):
    area_id:int | None=None
    work_date:date=Field(default_factory=date.today)
    start_time:time=Field(default_factory=get_current_time)
    end_time:time=Field(default_factory=get_time_onehour_later)

@WorkingHoursDoctorRouter.post("/add_workinghours_doctor")
def add_workinghours_doctor():
    pass

