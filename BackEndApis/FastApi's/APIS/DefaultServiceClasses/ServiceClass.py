import sqlalchemy
from fastapi import HTTPException, Depends
from sqlalchemy import  func,or_,select

from ..Security.JwtAuth import get_cur_user
from ..Security.authprotection1 import verifiypassword
from ..Orms.Users import users,doctors,patients


class DefaultService():

    def __init__(self,tablename):
        self.tablename=tablename

    def get_data(self,session):
        try:
            row=session.query(self.tablename).all()
            return  row

        except Exception as e:
            raise HTTPException(500,detail=e)

    def get_data_id(self,id:int,session):
        try:
            row=session.get(self.tablename,id)
            if row is None:
                raise HTTPException(404,f"{id} does not exists")
            return row
        except Exception as e:
            raise HTTPException(404,f"{id} does not exists")

    def add_date(self,data,session):
        try:
            row=self.tablename(**data.model_dump())
            session.add(row)
            session.commit()
            return "Data Added Successfully"
        except Exception as e:
            raise HTTPException(500,e)

    def delete_data_by_id(self,session,id:int):
        try:
            row=session.get(self.tablename,id)
            if row is None:
                raise HTTPException(404, f"{id} does not exists")
            session.delete(row)
            session.commit()
            return "Deleted Successfully"
        except Exception as e:
            raise HTTPException(404,f"{id} does not exists")

    def edit_Data_byid(self,id,data,session):
        row=session.get(self.tablename,id)
        if row is None:
            raise HTTPException(404,detail="ID NOT FOUND")
        try:
            for key,value in data.items():
                setattr(row,key,value)
            session.commit()
            return "ID UPDATED SUCCESSFULLY"
        except Exception:
            session.rollback()
            raise HTTPException(500,"SOMETHING WENT WRONG PLEASE TRY AGAIN")





    #AUTH Service Class

def login_correctOrnot(usernamee,passwordrn,session):
    identifier=usernamee.strip().lower()
    account=session.scalar(
        select(users).where(
            or_(
                func.lower(users.UserName)==identifier,
                func.lower(users.email)==identifier,
            )
        )
    )
    if account is None or not verifiypassword(
        current_pass=passwordrn,
        hashedPassword=account.password_hash,
    ):
        raise HTTPException(401,"INVALID USERNAME OR PASSWORD")
    return account




def delete_doctors_byid(id:int,session):
    doctos=session.get(doctors,id)
    if doctos is None:
        raise HTTPException(404,"ID NOT FOUND")
    doctos.is_active=False
    session.commit()
    return "DOCTOR MARKED AS INACTIVE"



#DOCTOR ADDING THEIR OWN WORKING HOURS  


# def add_doctors_workingHour(data,session,username=Depends(get_cur_user)):
#     stmt=select(users.id).where(users.UserName==username)
#     row=session.execute(stmt)
#     if not row.role=="doctor":
#         raise HTTPException(403,detail="YOUR NOT ALLOWED TO ACCESS OTHERS")
#     data["doctor_id"]=row.id


# def add_users_byusers(data,session):
#     try:
#         row=users(**data.model_dump())
#         session.add(row)
#         session.flush()
#         x={"user_id":row.id,"name":row.Name}
#         patientsrow=patients(**x)
#         session.add(patientsrow)
#
#         session.commit()
#
#     except Exception as e:
#         session.rollback()
#         raise HTTPException(500,"COULD NOT CREATE ACCOUNT")