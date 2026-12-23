from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from .authprotection1 import generate_hashedpassword
from ..Orms.Users import users,patients

def add_hashedpass(data,session):
    try:
        hasedpw=generate_hashedpassword(data.password_hash)
        data.password_hash=hasedpw
        data.email=str(data.email).strip().lower()
        finaldata=users(**data.model_dump(),role="patient")
        session.add(finaldata)
        session.flush()
        datax={"user_id":finaldata.id,"name":finaldata.Name}
        work=patients(**datax)
        session.add(work)
        session.commit()
        return "ADDED SUCCESSFULLY"
    except IntegrityError:
        session.rollback()
        raise HTTPException(409,detail="USERNAME OR EMAIL ALREADY EXISTS")
    except Exception as e:
        session.rollback()
        raise HTTPException(500,detail="COULD NOT CREATE ACC")

