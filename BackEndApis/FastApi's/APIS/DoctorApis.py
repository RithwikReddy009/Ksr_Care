from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from .Security.JwtAuth import checkrole
from ..get_session import get_session
from .DefaultServiceClasses.ServiceClass import DefaultService,delete_doctors_byid
from .Orms.Users import doctors
from pydantic import BaseModel, EmailStr, Field, field_validator
from .Orms.Users import users, areas, doctor_areas, appointments, patients, working_hours
from .Security.add_userswithsecurity import generate_hashedpassword
from datetime import datetime, date, timedelta, time


doctorRouter=APIRouter(tags=["/doctor"],prefix="/doctors")

doctorClass=DefaultService(doctors)


class getDoctorsModel(BaseModel):
    id:int
    user_id:int
    name:str
    specialty:str
    is_active:bool
    location:str

class getDoctorsAdminModel(getDoctorsModel):
    email:EmailStr | None

class addDoctorModels(BaseModel):
    user_id:int
    name:str
    specialty:str
    is_active:bool
    location:str


def seed_default_working_hours(session,doctor_id):
    today=date.today()
    for day_offset in range(365):
        work_date=today+timedelta(days=day_offset)
        existing=session.scalar(
            select(working_hours.id).where(
                working_hours.doctor_id==doctor_id,
                working_hours.work_date==work_date,
            )
        )
        if existing is not None:
            continue
        session.add(working_hours(
            doctor_id=doctor_id,
            work_date=work_date,
            start_time=time(9,0),
            end_time=time(12,0),
        ))
        session.add(working_hours(
            doctor_id=doctor_id,
            work_date=work_date,
            start_time=time(14,0),
            end_time=time(17,0),
        ))


@doctorRouter.get("/getAlldoctors",response_model=list[getDoctorsModel])
def getAlldoctors(session=Depends(get_session)):
    return session.query(doctors).filter(doctors.is_active==True).all()

@doctorRouter.get("/getAlldoctorsAdmin",response_model=list[getDoctorsAdminModel],dependencies=[Depends(checkrole("admin"))])
def get_all_doctors_admin(session=Depends(get_session)):
    rows=session.execute(
        select(doctors,users.email).join(users,users.id==doctors.user_id)
    ).all()
    return [
        {
            "id":doctor.id,
            "user_id":doctor.user_id,
            "name":doctor.name,
            "specialty":doctor.specialty,
            "is_active":doctor.is_active,
            "location":doctor.location,
            "email":email,
        }
        for doctor,email in rows
    ]

@doctorRouter.post("/createdoctor",dependencies=[Depends(checkrole("admin"))])
def create_doctor(data:addDoctorModels,session=Depends(get_session)):
    doctor=doctors(**data.model_dump())
    session.add(doctor)
    session.flush()
    seed_default_working_hours(session,doctor.id)
    session.commit()
    session.refresh(doctor)
    return "Data Added Successfully"

@doctorRouter.put("/updateDoctors",dependencies=[Depends(checkrole("admin"))])
def edit_doctor(id:int,data:addDoctorModels,session=Depends(get_session)):
    return doctorClass.edit_Data_byid(id=id,data=data,session=session)

@doctorRouter.delete("/deleteDoctor",dependencies=[Depends(checkrole("admin"))])
def delete_doctor(id:int,session=Depends(get_session)):
    if session.get(doctors,id) is None:
        raise HTTPException(404,"DOCTOR NOT FOUND")
    if future_appointments_for_doctor(session,id):
        raise HTTPException(409,"FUTURE APPOINTMENTS MUST BE REASSIGNED BEFORE DEACTIVATION")
    return delete_doctors_byid(id=id,session=session)

@doctorRouter.post("/activate/{doctor_id}",dependencies=[Depends(checkrole("admin"))])
def activate_doctor(doctor_id:int,session=Depends(get_session)):
    doctor=session.get(doctors,doctor_id)
    if doctor is None:
        raise HTTPException(404,"DOCTOR NOT FOUND")
    if doctor.is_active:
        return {"doctor_id":doctor.id,"is_active":True,"detail":"DOCTOR ALREADY ACTIVE"}
    doctor.is_active=True
    try:
        session.commit()
    except SQLAlchemyError:
        session.rollback()
        raise HTTPException(500,"COULD NOT ACTIVATE DOCTOR")
    return {"doctor_id":doctor.id,"is_active":True,"detail":"DOCTOR ACTIVATED"}


class OnboardDoctorModel(BaseModel):
    name:str=Field(min_length=2,max_length=60)
    specialty:str=Field(min_length=2,max_length=60)
    location:str=Field(min_length=2,max_length=60)
    areas:list[str]=Field(default_factory=list,max_length=20)
    username:str=Field(min_length=3,max_length=60)
    email:EmailStr
    password:str=Field(min_length=12,max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls,value):
        return str(value).strip().lower()


@doctorRouter.post("/onboard",status_code=201,dependencies=[Depends(checkrole("admin"))])
def onboard_doctor(data:OnboardDoctorModel,session=Depends(get_session)):
    existing=session.scalar(
        select(users.id).where(
            (users.UserName==data.username)|(users.email==data.email)
        )
    )
    if existing is not None:
        raise HTTPException(409,"USERNAME ALREADY EXISTS")
    try:
        account=users(
            Name=data.name,
            UserName=data.username,
            email=str(data.email),
            password_hash=generate_hashedpassword(data.password),
            role="doctor",
        )
        session.add(account)
        session.flush()
        doctor=doctors(
            user_id=account.id,
            name=data.name,
            specialty=data.specialty,
            is_active=True,
            location=data.location,
        )
        session.add(doctor)
        session.flush()
        for area_name in dict.fromkeys(data.areas):
            area=session.scalar(select(areas).where(areas.areaname==area_name))
            if area is None:
                area=areas(areaname=area_name)
                session.add(area)
                session.flush()
            session.add(doctor_areas(doctor_id=doctor.id,area_id=area.id))
        seed_default_working_hours(session,doctor.id)
        session.commit()
        session.refresh(doctor)
        return {"doctor_id":doctor.id,"username":account.UserName}
    except IntegrityError:
        session.rollback()
        raise HTTPException(409,"USERNAME ALREADY EXISTS")
    except Exception:
        session.rollback()
        raise HTTPException(500,"COULD NOT ONBOARD DOCTOR")


class Reassignment(BaseModel):
    appointment_id:int
    new_doctor_id:int


class RemoveDoctorRequest(BaseModel):
    reassignments:list[Reassignment]=Field(default_factory=list)


def future_appointments_for_doctor(session,doctor_id):
    now=datetime.now()
    return session.scalars(
        select(appointments).where(
            appointments.doctor_id==doctor_id,
            appointments.starts_at>=now,
        ).order_by(appointments.starts_at)
    ).all()


@doctorRouter.get("/removal-preview/{doctor_id}",dependencies=[Depends(checkrole("admin"))])
def preview_doctor_removal(doctor_id:int,session=Depends(get_session)):
    doctor=session.get(doctors,doctor_id)
    if doctor is None:
        raise HTTPException(404,"DOCTOR NOT FOUND")
    affected=[]
    candidates=session.scalars(
        select(doctors).where(
            doctors.specialty==doctor.specialty,
            doctors.is_active==True,
            doctors.id!=doctor_id,
        )
    ).all()
    for appointment in future_appointments_for_doctor(session,doctor_id):
        patient=session.get(patients,appointment.patient_id)
        available=[]
        for candidate in candidates:
            conflict=session.scalar(
                select(appointments.id).where(
                    appointments.doctor_id==candidate.id,
                    appointments.starts_at==appointment.starts_at,
                )
            )
            if conflict is None:
                available.append({"doctor_id":candidate.id,"name":candidate.name})
        affected.append({
            "appointment_id":appointment.id,
            "patient_name":patient.name if patient else "Unknown patient",
            "starts_at":appointment.starts_at,
            "available_doctors":available,
        })
    return {"doctor":{"doctor_id":doctor.id,"name":doctor.name,"specialty":doctor.specialty},"appointments":affected}


@doctorRouter.post("/remove/{doctor_id}",dependencies=[Depends(checkrole("admin"))])
def remove_doctor_with_reassignment(
    doctor_id:int,
    data:RemoveDoctorRequest,
    session=Depends(get_session),
):
    doctor=session.get(doctors,doctor_id)
    if doctor is None:
        raise HTTPException(404,"DOCTOR NOT FOUND")
    affected=future_appointments_for_doctor(session,doctor_id)
    mappings={item.appointment_id:item.new_doctor_id for item in data.reassignments}
    affected_ids={appointment.id for appointment in affected}
    if set(mappings)!=affected_ids:
        raise HTTPException(409,"EVERY FUTURE APPOINTMENT MUST BE REASSIGNED")

    for appointment in affected:
        new_doctor_id=mappings[appointment.id]
        new_doctor=session.get(doctors,new_doctor_id)
        if (
            new_doctor is None
            or not new_doctor.is_active
            or new_doctor.specialty!=doctor.specialty
            or new_doctor.id==doctor_id
        ):
            raise HTTPException(409,"REASSIGNMENT DOCTOR IS INVALID")
        conflict=session.scalar(
            select(appointments).where(
                appointments.doctor_id==new_doctor_id,
                appointments.starts_at==appointment.starts_at,
                appointments.id!=appointment.id,
            )
        )
        if conflict is not None:
            raise HTTPException(409,"A REASSIGNMENT SLOT IS ALREADY BOOKED")

    try:
        for appointment in affected:
            appointment.doctor_id=mappings[appointment.id]
        doctor.is_active=False
        session.commit()
    except Exception:
        session.rollback()
        raise HTTPException(500,"COULD NOT REMOVE DOCTOR")
    return {"detail":"DOCTOR REMOVED","appointments_reassigned":len(affected)}

