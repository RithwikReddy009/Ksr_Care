from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from ..DefaultServiceClasses.ServiceClass import login_correctOrnot
from ...get_session import get_session
from ..ResponseModel.ReponseModel import add_users_models
from ...APIS.UserApis import add_users
from .JwtAuth import generate_token,AuthStandardsResponseModelLogin
class LoginPage(BaseModel):
    username:str
    password:str

loginRouter=APIRouter(tags=["Login"],prefix="/login")

@loginRouter.post("/login",response_model=AuthStandardsResponseModelLogin)
def login(login:LoginPage,session=Depends(get_session)):
    if login_correctOrnot(login.username,login.password,session=session):
         return AuthStandardsResponseModelLogin(
             access_token=generate_token(username=login.username),
             expires_in=30*60
         )

    raise HTTPException(401,"INVAILD USERNAME OR PASSWORD")

@loginRouter.post("sign_up")
def sign_up(info:add_users_models,sessions=Depends(get_session)):
     return add_users(data=info,session=sessions)




