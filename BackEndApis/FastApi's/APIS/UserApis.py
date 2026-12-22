from fastapi.params import Depends
from sqlalchemy.orm import sessionmaker
from fastapi import APIRouter
from .Orms.Users import users
from ..get_session import get_session
from .DefaultServiceClasses.ServiceClass import DefaultService
from .ResponseModel.ReponseModel import user_response_model,user_response_model_byid,add_users_models
from .Security.add_userswithsecurity import add_hashedpass
from .Security.JwtAuth import get_cur_user,checkrole
router=APIRouter(prefix="/users",tags=["users"],dependencies=[Depends(checkrole("admin"))])

serviceClass=DefaultService(users)


@router.get("/get_users",response_model=list[user_response_model])
def get_users(session=Depends(get_session)):
    return serviceClass.get_data(session)
@router.get("/get_users_byid",response_model=user_response_model_byid)
def get_users_byid(id:int,session=Depends(get_session)):
    return serviceClass.get_data_id(id,session)
@router.post("/add_users",status_code=201)
def add_users(data:add_users_models,session=Depends(get_session)):
    return add_hashedpass(data=data,session=session)
@router.delete("/delete_user_byId")
def delete_user(id:int,session=Depends(get_session)):
    return serviceClass.delete_data_by_id(id=id,session=session)

