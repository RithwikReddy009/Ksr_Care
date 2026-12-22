from datetime import datetime, date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from .Security.JwtAuth import get_cur_user
from ..get_session import get_session
from .getpatients_apointments import getur_appointment
from .Security.JwtAuth import checkrole
from .Orms.Users import users, patients, doctors, working_hours, appointments

Router=APIRouter(tags=["appointments"],prefix="/appointments")

class get_appoitments_BaseModel(BaseModel):
    appointmentID:int
    DoctorName:str
    specialty:str
    start:datetime

class CreateAppointment(BaseModel):
    doctor_id:int
    starts_at:datetime
    reason:str=Field(min_length=3,max_length=500)

class RescheduleAppointment(BaseModel):
    starts_at:datetime

class AppointmentSlot(BaseModel):
    starts_at:datetime
    available:bool


def validate_change_notice(appointment):
    if appointment.starts_at-datetime.now()<timedelta(minutes=30):
        raise HTTPException(
            400,
            "APPOINTMENTS CAN ONLY BE CANCELLED OR RESCHEDULED AT LEAST 30 MINUTES BEFORE START",
        )


def get_patient_for_username(session,username):
    user_id=session.scalar(select(users.id).where(users.UserName==username))
    if user_id is None:
        raise HTTPException(404,"USER NOT FOUND")
    patient_id=session.scalar(select(patients.id).where(patients.user_id==user_id))
    if patient_id is None:
        raise HTTPException(404,"PATIENT PROFILE NOT FOUND")
    return patient_id


def validate_appointment_slot(session,doctor_id,starts_at,appointment_id=None):
    doctor=session.get(doctors,doctor_id)
    if doctor is None or not doctor.is_active:
        raise HTTPException(404,"ACTIVE DOCTOR NOT FOUND")

    if starts_at <= datetime.now():
        raise HTTPException(400,"PAST SLOTS CANNOT BE BOOKED")
    if starts_at.second != 0 or starts_at.microsecond != 0:
        raise HTTPException(400,"INVALID SLOT")

    minutes_since_hour=starts_at.minute
    if minutes_since_hour not in (0,20,40):
        raise HTTPException(400,"EVERY SLOT MUST START AT A 20-MINUTE INTERVAL")

    work_row=session.scalar(
        select(working_hours).where(
            working_hours.doctor_id==doctor_id,
            working_hours.work_date==starts_at.date(),
            working_hours.start_time<=starts_at.time(),
            working_hours.end_time>= (starts_at+timedelta(minutes=20)).time(),
        )
    )
    if work_row is None:
        raise HTTPException(400,"DOCTOR IS NOT WORKING AT THIS TIME")

    existing=session.scalar(
        select(appointments).where(
            appointments.doctor_id==doctor_id,
            appointments.starts_at==starts_at,
        )
    )
    if existing is not None and (appointment_id is None or existing.id!=appointment_id):
        raise HTTPException(409,"THIS SLOT HAS JUST BEEN TAKEN")


def validate_one_booking_per_patient_per_doctor_per_day(
    session,
    patient_id,
    doctor_id,
    starts_at,
    appointment_id=None,
):
    day_start=datetime.combine(starts_at.date(),datetime.min.time())
    day_end=day_start+timedelta(days=1)
    existing=session.scalar(
        select(appointments).where(
            appointments.patient_id==patient_id,
            appointments.doctor_id==doctor_id,
            appointments.starts_at>=day_start,
            appointments.starts_at<day_end,
        )
    )
    if existing is not None and (appointment_id is None or existing.id!=appointment_id):
        raise HTTPException(
            409,
            "YOU CAN BOOK ONLY ONE SLOT WITH THIS DOCTOR ON THE SAME DAY",
        )


@Router.get("/my",response_model=list[get_appoitments_BaseModel],dependencies=[Depends(checkrole("patient"))])
def get_ur_appointments(session=Depends(get_session),username=Depends(get_cur_user)):
    return getur_appointment(session=session,username=username)


@Router.get("/slots/{doctor_id}",response_model=list[AppointmentSlot])
def get_slots(
    doctor_id:int,
    selected_date:date=Query(...,alias="date"),
    session=Depends(get_session),
):
    doctor=session.get(doctors,doctor_id)
    if doctor is None or not doctor.is_active:
        raise HTTPException(404,"ACTIVE DOCTOR NOT FOUND")

    work_rows=session.scalars(
        select(working_hours).where(
            working_hours.doctor_id==doctor_id,
            working_hours.work_date==selected_date,
        ).order_by(working_hours.start_time)
    ).all()

    slots=[]
    now=datetime.now()
    for work_row in work_rows:
        current=datetime.combine(selected_date,work_row.start_time)
        end=datetime.combine(selected_date,work_row.end_time)
        while current+timedelta(minutes=20)<=end:
            if current>now:
                booked=session.scalar(
                    select(appointments.id).where(
                        appointments.doctor_id==doctor_id,
                        appointments.starts_at==current,
                    )
                )
                slots.append(AppointmentSlot(starts_at=current,available=booked is None))
            current+=timedelta(minutes=20)
    return slots


@Router.post("/book",status_code=201,dependencies=[Depends(checkrole("patient"))])
def book_appointment(
    data:CreateAppointment,
    session=Depends(get_session),
    username=Depends(get_cur_user),
):
    patient_id=get_patient_for_username(session,username)
    validate_appointment_slot(session,data.doctor_id,data.starts_at)
    validate_one_booking_per_patient_per_doctor_per_day(
        session,
        patient_id,
        data.doctor_id,
        data.starts_at,
    )
    appointment=appointments(
        patient_id=patient_id,
        doctor_id=data.doctor_id,
        starts_at=data.starts_at,
        reason=data.reason.strip(),
    )
    try:
        session.add(appointment)
        session.commit()
        session.refresh(appointment)
    except IntegrityError:
        session.rollback()
        raise HTTPException(409,"THIS SLOT HAS JUST BEEN TAKEN")
    return {"appointment_id":appointment.id,"doctor_id":data.doctor_id,"starts_at":data.starts_at}


@Router.delete("/{appointment_id}",status_code=200,dependencies=[Depends(checkrole("patient"))])
def cancel_appointment(
    appointment_id:int,
    session=Depends(get_session),
    username=Depends(get_cur_user),
):
    patient_id=get_patient_for_username(session,username)
    appointment=session.get(appointments,appointment_id)
    if appointment is None or appointment.patient_id!=patient_id:
        raise HTTPException(404,"APPOINTMENT NOT FOUND")
    validate_change_notice(appointment)
    session.delete(appointment)
    session.commit()
    return {"detail":"APPOINTMENT CANCELLED"}


@Router.patch("/{appointment_id}/reschedule",dependencies=[Depends(checkrole("patient"))])
def reschedule_appointment(
    appointment_id:int,
    data:RescheduleAppointment,
    session=Depends(get_session),
    username=Depends(get_cur_user),
):
    patient_id=get_patient_for_username(session,username)
    appointment=session.get(appointments,appointment_id)
    if appointment is None or appointment.patient_id!=patient_id:
        raise HTTPException(404,"APPOINTMENT NOT FOUND")
    validate_change_notice(appointment)
    validate_appointment_slot(session,appointment.doctor_id,data.starts_at,appointment_id)
    validate_one_booking_per_patient_per_doctor_per_day(
        session,
        patient_id,
        appointment.doctor_id,
        data.starts_at,
        appointment_id,
    )
    appointment.starts_at=data.starts_at
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(409,"THIS SLOT HAS JUST BEEN TAKEN")
    return {"appointment_id":appointment.id,"doctor_id":appointment.doctor_id,"starts_at":appointment.starts_at}


def get_doctor_for_username(session,username):
    user_id=session.scalar(select(users.id).where(users.UserName==username))
    if user_id is None:
        raise HTTPException(404,"DOCTOR ACCOUNT NOT FOUND")
    doctor=session.scalar(select(doctors).where(doctors.user_id==user_id))
    if doctor is None:
        raise HTTPException(404,"DOCTOR PROFILE NOT FOUND")
    return doctor


@Router.get("/doctor/today",dependencies=[Depends(checkrole("doctor"))])
def get_doctor_today(
    session=Depends(get_session),
    username=Depends(get_cur_user),
):
    doctor=get_doctor_for_username(session,username)
    today=date.today()
    rows=session.scalars(
        select(appointments).where(
            appointments.doctor_id==doctor.id,
            appointments.starts_at>=datetime.combine(today,datetime.min.time()),
            appointments.starts_at<datetime.combine(today+timedelta(days=1),datetime.min.time()),
        ).order_by(appointments.starts_at)
    ).all()
    result=[]
    for appointment in rows:
        patient=session.get(patients,appointment.patient_id)
        result.append({
            "appointment_id":appointment.id,
            "patient_name":patient.name if patient else "Unknown patient",
            "starts_at":appointment.starts_at,
            "reason":appointment.reason,
        })
    return result


@Router.delete("/doctor/{appointment_id}",dependencies=[Depends(checkrole("doctor"))])
def doctor_cancel_appointment(
    appointment_id:int,
    session=Depends(get_session),
    username=Depends(get_cur_user),
):
    doctor=get_doctor_for_username(session,username)
    appointment=session.get(appointments,appointment_id)
    if appointment is None or appointment.doctor_id!=doctor.id:
        raise HTTPException(404,"APPOINTMENT NOT FOUND")
    validate_change_notice(appointment)
    session.delete(appointment)
    session.commit()
    return {"detail":"APPOINTMENT CANCELLED"}


@Router.patch("/doctor/{appointment_id}/reschedule",dependencies=[Depends(checkrole("doctor"))])
def doctor_reschedule_appointment(
    appointment_id:int,
    data:RescheduleAppointment,
    session=Depends(get_session),
    username=Depends(get_cur_user),
):
    doctor=get_doctor_for_username(session,username)
    appointment=session.get(appointments,appointment_id)
    if appointment is None or appointment.doctor_id!=doctor.id:
        raise HTTPException(404,"APPOINTMENT NOT FOUND")
    validate_change_notice(appointment)
    validate_appointment_slot(session,doctor.id,data.starts_at,appointment_id)
    validate_one_booking_per_patient_per_doctor_per_day(
        session,
        appointment.patient_id,
        doctor.id,
        data.starts_at,
        appointment_id,
    )
    appointment.starts_at=data.starts_at
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(409,"THIS SLOT HAS JUST BEEN TAKEN")
    return {"appointment_id":appointment.id,"doctor_id":doctor.id,"starts_at":appointment.starts_at}
