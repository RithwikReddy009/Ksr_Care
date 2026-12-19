from fastapi import APIRouter
from fastapi.params import Depends
from pydantic import BaseModel

from .Security.JwtAuth import checkrole
from .DefaultServiceClasses.ServiceClass import DefaultService
from .Orms.Users import areas
from ..get_session import get_session
areaRouter=APIRouter(tags=["areas"],prefix="/areas",dependencies=[Depends(checkrole("admin"))])

areaClass=DefaultService(areas)

class AreaModel(BaseModel):
    id:int
    areaname:str

class AreaModelCreate(BaseModel):
    areaname:str

@areaRouter.get("/getAreas",response_model=list[AreaModel])
def getAreas(session=Depends(get_session)):
    return areaClass.get_data(session=session)

@areaRouter.post("/createArea")
def createArea(data:AreaModelCreate,session=Depends(get_session)):
    return areaClass.add_date(data=data,session=session)



