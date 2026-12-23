import jwt
from datetime import datetime, timezone, timedelta
import os
from dotenv import load_dotenv
from pydantic import BaseModel, EmailStr
from sqlalchemy import select

from ..Orms.Users import users
from ...get_session import get_session

from pathlib import Path

load_dotenv(Path(__file__).resolve().parents[3] / ".env")
load_dotenv(Path(__file__).resolve().parents[3] / "FastApi's" / ".env")
load_dotenv(Path(__file__).resolve().parents[3] / "FastApi's" / "APIS" / "Security" / ".env")

key=os.getenv("SECRET_KEY")
algorithim=os.getenv("ALGORITHM","HS256")
if not key:
    raise RuntimeError("SECRET_KEY must be set in the backend environment")
if len(key.strip())<32:
    raise RuntimeError("SECRET_KEY must contain at least 32 characters")

jwt_issuer=os.getenv("JWT_ISSUER","ksr-care")
jwt_audience=os.getenv("JWT_AUDIENCE","ksr-care-api")


def generate_token(username:str,role:str|None=None):
    payload={
        "sub":username,
        "Name":username,
        "iss":jwt_issuer,
        "aud":jwt_audience,
        "iat":datetime.now(timezone.utc),
        "nbf":datetime.now(timezone.utc),
        "exp":datetime.now(timezone.utc)+timedelta(minutes=30)
    }
    if role is not None:
        payload["role"]=role
    return jwt.encode(payload=payload,key=key,algorithm=algorithim)


from fastapi import Depends,HTTPException
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials

bearer=HTTPBearer()

def get_cur_user(creds:HTTPAuthorizationCredentials=Depends(bearer)):
    try:
        payload=jwt.decode(
            creds.credentials,
            key,
            algorithms=[algorithim],
            issuer=jwt_issuer,
            audience=jwt_audience,
            options={"require":["sub","exp","iat","nbf","iss","aud"]},
        )
    except jwt.PyJWTError:
        raise HTTPException(status_code=401,detail="INVALID OR EXPIRED TOKEN")
    return payload["sub"]



class AuthStandardsResponseModelLogin(BaseModel):
    access_token:str
    token_type:str="bearer"
    expires_in:int
    role:str
    username:str
    email:EmailStr | None



def checkrole(role:str):
    def checker(username=Depends(get_cur_user),session=Depends(get_session)):
            stmt=select(users.role).where(users.UserName==username)
            givenrole=session.scalar(stmt)
            if givenrole==role:
                return True
            raise HTTPException(403,"FORBIDDEN ACCESS")
    return checker