from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Literal

class user_response_model(BaseModel):
    id:int
    Name:str
    UserName:str
    email:EmailStr | None
    role:str

class user_response_model_byid(BaseModel):
    id:int
    Name:str
    UserName:str
    email:EmailStr | None
    role:str

class add_users_models(BaseModel):
    Name:str=Field(min_length=2,max_length=50)
    UserName:str=Field(min_length=3,max_length=60)
    email:EmailStr
    password_hash:str=Field(min_length=8,max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls,value):
        return str(value).strip().lower()