import jwt
from datetime import datetime, timezone, timedelta
import os
from dotenv import load_dotenv
from pydantic import BaseModel
from sqlalchemy import select

from ..Orms.Users import users
from ...get_session import get_session

load_dotenv()

key=os.getenv("SECRET_KEY")
algorithim=os.getenv("ALGORITHM")


def generate_token(username:str):
    payload={
        "Name":username,
        "exp":datetime.now(timezone.utc)+timedelta(minutes=30)
    }
    return jwt.encode(payload=payload,key=key,algorithm=algorithim)


from fastapi import Depends,HTTPException
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials

bearer=HTTPBearer()

def get_cur_user(creds:HTTPAuthorizationCredentials=Depends(bearer)):
    try:
        payload=jwt.decode(creds.credentials,key,algorithms=[algorithim])
    except jwt.InvalidTokenError:
        raise HTTPException(401,"INVAID OR EXPIRED TOKEN")
    return payload["Name"]



class AuthStandardsResponseModelLogin(BaseModel):
    access_token:str
    token_type:str="bearer"
    expires_in:int



def checkrole(role:str):
    def checker(username=Depends(get_cur_user),session=Depends(get_session)):
            stmt=select(users.role).where(users.UserName==username)
            givenrole=session.scalar(stmt)
            if givenrole==role:
                return True
            raise HTTPException(403,"FORBIDDEN ACCESS")
    return checker