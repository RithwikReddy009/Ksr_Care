from pydantic import BaseModel
from typing import Literal

class user_response_model(BaseModel):
    id:int
    Name:str
    UserName:str
    role:str

class user_response_model_byid(BaseModel):
    id:int
    Name:str
    UserName:str
    password_hash: str
    role:str

class add_users_models(BaseModel):
    Name:str
    UserName:str
    password_hash: str