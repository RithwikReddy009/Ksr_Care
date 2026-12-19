from fastapi import APIRouter, Depends

from .Security.JwtAuth import checkrole
from ..get_session import get_session
from .DefaultServiceClasses.ServiceClass import DefaultService,delete_doctors_byid
from .Orms.Users import doctors
from pydantic import BaseModel


doctorRouter=APIRouter(tags=["/doctor"],prefix="/doctors")

doctorClass=DefaultService(doctors)


class getDoctorsModel(BaseModel):
    id:int
    user_id:int
    name:str
    specialty:str
    is_active:bool
    location:str

class addDoctorModels(BaseModel):
    user_id:int
    name:str
    specialty:str
    is_active:bool
    location:str


@doctorRouter.get("/getAlldoctors",response_model=list[getDoctorsModel])
def getAlldoctors(session=Depends(get_session)):
    return doctorClass.get_data(session=session)
@doctorRouter.post("/createdoctor")
def create_doctor(data:addDoctorModels,session=Depends(get_session)):
    return doctorClass.add_date(data=data,session=session)

@doctorRouter.put("/updateDoctors")
def edit_doctor(id:int,data:addDoctorModels,session=Depends(get_session)):
    return doctorClass.edit_Data_byid(id=id,data=data,session=session)

@doctorRouter.delete("/deleteDoctor")
def delete_doctor(id:int,session=Depends(get_session)):
    return delete_doctors_byid(id=id,session=session)

