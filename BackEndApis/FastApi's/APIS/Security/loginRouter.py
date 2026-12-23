from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timedelta
from pydantic import AliasChoices, BaseModel, Field, field_validator
from threading import Lock
import os
from ..DefaultServiceClasses.ServiceClass import login_correctOrnot
from ...get_session import get_session
from ..ResponseModel.ReponseModel import add_users_models
from .JwtAuth import generate_token,AuthStandardsResponseModelLogin
from .add_userswithsecurity import add_hashedpass
class LoginPage(BaseModel):
    identifier:str=Field(
        min_length=3,
        max_length=254,
        validation_alias=AliasChoices("identifier","username"),
    )
    password:str=Field(min_length=8,max_length=128)

    @field_validator("identifier")
    @classmethod
    def normalize_identifier(cls,value):
        return value.strip()

login_attempts={}
login_attempts_lock=Lock()
maximum_attempts=5
lockout_minutes=15
redis_client=None

try:
    redis_url=os.getenv("REDIS_URL")
    if redis_url:
        from redis import Redis
        redis_client=Redis.from_url(redis_url,decode_responses=True)
except Exception:
    redis_client=None


def login_is_locked(username):
    if redis_client is not None:
        try:
            return redis_client.get(f"ksr-care:login-lock:{username.lower()}") is not None
        except Exception:
            pass
    now=datetime.now()
    with login_attempts_lock:
        record=login_attempts.get(username.lower())
        if record is None:
            return False
        if record["locked_until"] and record["locked_until"]>now:
            return True
        if record["locked_until"] and record["locked_until"]<=now:
            login_attempts.pop(username.lower(),None)
    return False


def record_failed_login(username):
    if redis_client is not None:
        try:
            key=f"ksr-care:login-failures:{username.lower()}"
            failures=redis_client.incr(key)
            redis_client.expire(key,lockout_minutes*60)
            if failures>=maximum_attempts:
                redis_client.set(
                    f"ksr-care:login-lock:{username.lower()}",
                    "1",
                    ex=lockout_minutes*60,
                )
            return
        except Exception:
            pass
    now=datetime.now()
    with login_attempts_lock:
        key=username.lower()
        record=login_attempts.setdefault(key,{"failures":0,"locked_until":None})
        record["failures"]+=1
        if record["failures"]>=maximum_attempts:
            record["locked_until"]=now+timedelta(minutes=lockout_minutes)


def record_successful_login(username):
    if redis_client is not None:
        try:
            redis_client.delete(
                f"ksr-care:login-failures:{username.lower()}",
                f"ksr-care:login-lock:{username.lower()}",
            )
            return
        except Exception:
            pass
    with login_attempts_lock:
        login_attempts.pop(username.lower(),None)

loginRouter=APIRouter(tags=["Login"],prefix="/login")

@loginRouter.post("/login",response_model=AuthStandardsResponseModelLogin)
def login(login:LoginPage,session=Depends(get_session)):
    if login_is_locked(login.identifier):
        raise HTTPException(429,"TOO MANY LOGIN ATTEMPTS. TRY AGAIN LATER")
    try:
        account=login_correctOrnot(login.identifier,login.password,session=session)
        record_successful_login(login.identifier)
        return AuthStandardsResponseModelLogin(
            access_token=generate_token(username=account.UserName,role=account.role),
            expires_in=30*60,
            role=account.role,
            username=account.UserName,
            email=account.email,
        )
    except HTTPException:
        record_failed_login(login.identifier)
        raise HTTPException(401,"INVALID USERNAME OR PASSWORD")

@loginRouter.post("/sign_up",status_code=201)
def sign_up(info:add_users_models,sessions=Depends(get_session)):
     return add_hashedpass(data=info,session=sessions)




