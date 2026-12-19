from fastapi import HTTPException
from fastapi.params import Depends
from sqlalchemy import select

from ..get_session import get_session
from .Orms.Users import users,patients,appointments,doctors
from .Security.JwtAuth import checkrole,get_cur_user
#/Patients getting their appointments


def get_idviaUsername(username,session):
    stmt=select(users.id).where(users.UserName==username)
    id=session.scalar(stmt)
    if id is None:
        raise HTTPException(404,"ID NOT FOUND")
    return id


def getpatientid(userid:int,session):
    stmt=select(patients.id).where(patients.user_id==userid)
    patientsid=session.scalar(stmt)
    if patientsid is None:
        raise HTTPException(404,"ID NOT FOUND")
    return patientsid

#DONE

def get_doctor_details_byid(doctor_id:int,session):
    row=session.get(doctors,doctor_id)
    if row is None:
        raise HTTPException(404,"DOCTOR NOT FOUND")
    return (row.name,row.specialty)


def check_appointments_inAppointmentsTable(patientsId:int,session):
    emlist=[]
    rows =(session.query(appointments).
    filter(appointments.patient_id==patientsId)
    .order_by(appointments.starts_at).all())
    if not rows:
        return []
    for x in rows:
        doctorinfo=get_doctor_details_byid(x.doctor_id,session=session)
        emlist.append({
            "appointmentID":x.id,
            "DoctorName":doctorinfo[0],
            "specialty":doctorinfo[1],
            "start":x.starts_at
        })
    return emlist

def getur_appointment(session,username):
    id=get_idviaUsername(username=username,session=session)
    patientsid=getpatientid(userid=id,session=session)

    info=check_appointments_inAppointmentsTable(patientsId=patientsid,session=session)
    return info



