from datetime import datetime

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from .Security.JwtAuth import get_cur_user
from ..get_session import get_session
from .getpatients_apointments import getur_appointment
from .Security.JwtAuth import checkrole

Router=APIRouter(tags=["get_my_appoitments"],prefix="/get_my_appoitments",dependencies=[Depends(checkrole("patient"))])

class get_appoitments_BaseModel(BaseModel):
    appointmentID:int
    DoctorName:str
    specialty:str
    start:datetime
@Router.get("/getmyappoitments",response_model=list[get_appoitments_BaseModel])
def get_ur_appointments(session=Depends(get_session),username=Depends(get_cur_user)):
    return getur_appointment(session=session,username=username)
