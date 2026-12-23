from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import os
import logging
import uuid
from sqlalchemy import select

from .APIS.UserApis import router as UserRouters
from .APIS.Security.loginRouter import loginRouter
from .APIS.AreasApis import areaRouter
from .APIS.DoctorApis import doctorRouter
from .APIS.working_hoursADMIN import WorkingHoursAdminRouter, WorkingHoursDoctorRouter
from .APIS.APIpatients_appoitments import Router
app=FastAPI()
logger=logging.getLogger("ksr_care")
logging.basicConfig(
    level=logging.INFO if os.getenv("ENVIRONMENT","development")!="production" else logging.WARNING,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
environment=os.getenv("ENVIRONMENT","development")


@app.on_event("startup")
def seed_admin_account():
    admin_username=os.getenv("ADMIN_USERNAME")
    admin_password=os.getenv("ADMIN_PASSWORD")
    admin_email=os.getenv("ADMIN_EMAIL")
    if environment=="production" and (not admin_username or not admin_password or not admin_email):
        raise RuntimeError("ADMIN_USERNAME, ADMIN_EMAIL and ADMIN_PASSWORD are required in production")
    if not admin_username or not admin_password:
        return
    if len(admin_password)<12:
        raise RuntimeError("ADMIN_PASSWORD must contain at least 12 characters")

    from .APIS.Orms.Users import users
    from .get_session import sessionx
    from .APIS.Security.authprotection1 import generate_hashedpassword

    session=sessionx()
    try:
        existing=session.scalar(select(users).where(users.UserName==admin_username))
        if existing is None:
            if not admin_email:
                raise RuntimeError("ADMIN_EMAIL is required when seeding an admin account")
            session.add(users(
                Name="Hospital Admin",
                UserName=admin_username,
                email=admin_email.strip().lower(),
                password_hash=generate_hashedpassword(admin_password),
                role="admin",
            ))
            session.commit()
        elif existing.email is None and admin_email:
            existing.email=admin_email.strip().lower()
            session.commit()
    finally:
        session.close()


@app.on_event("startup")
def seed_default_doctor_working_hours():
    from datetime import date, timedelta, time
    from sqlalchemy import select
    from .APIS.Orms.Users import doctors, working_hours
    from .get_session import sessionx

    today=date.today()
    session=sessionx()
    try:
        doctor_rows=session.scalars(select(doctors).where(doctors.is_active==True)).all()
        for doctor in doctor_rows:
            for day_offset in range(365):
                work_date=today+timedelta(days=day_offset)
                existing=session.scalar(
                    select(working_hours.id).where(
                        working_hours.doctor_id==doctor.id,
                        working_hours.work_date==work_date,
                    )
                )
                if existing is not None:
                    continue
                session.add(working_hours(
                    doctor_id=doctor.id,
                    work_date=work_date,
                    start_time=time(9,0),
                    end_time=time(12,0),
                ))
                session.add(working_hours(
                    doctor_id=doctor.id,
                    work_date=work_date,
                    start_time=time(14,0),
                    end_time=time(17,0),
                ))
        session.commit()
    finally:
        session.close()
allowed_origins=[
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET","POST","PUT","PATCH","DELETE","OPTIONS"],
    allow_headers=["Authorization","Content-Type","Accept"],
)

@app.middleware("http")
async def add_security_headers(request,call_next):
    response=await call_next(request)
    request_id=request.headers.get("x-request-id") or str(uuid.uuid4())
    response.headers["X-Request-ID"]=request_id
    response.headers["X-Content-Type-Options"]="nosniff"
    response.headers["X-Frame-Options"]="DENY"
    response.headers["Referrer-Policy"]="strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"]="camera=(), microphone=(), geolocation=()"
    response.headers["Cache-Control"]="no-store"
    if environment=="production":
        response.headers["Strict-Transport-Security"]="max-age=31536000; includeSubDomains"
    return response


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request:Request,exc:RequestValidationError):
    request_id=request.headers.get("x-request-id") or str(uuid.uuid4())
    logger.warning("Validation error request_id=%s path=%s",request_id,request.url.path)
    return JSONResponse(status_code=422,content={"detail":"INVALID REQUEST","request_id":request_id})


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request:Request,exc:StarletteHTTPException):
    request_id=request.headers.get("x-request-id") or str(uuid.uuid4())
    if exc.status_code>=500:
        logger.error("HTTP error request_id=%s path=%s status=%s",request_id,request.url.path,exc.status_code)
    return JSONResponse(status_code=exc.status_code,content={"detail":exc.detail,"request_id":request_id})


@app.exception_handler(Exception)
async def unhandled_exception_handler(request:Request,exc:Exception):
    request_id=request.headers.get("x-request-id") or str(uuid.uuid4())
    logger.exception("Unhandled error request_id=%s path=%s",request_id,request.url.path)
    return JSONResponse(status_code=500,content={"detail":"INTERNAL SERVER ERROR","request_id":request_id})
app.include_router(loginRouter)
app.include_router(Router)
app.include_router(WorkingHoursAdminRouter)
app.include_router(WorkingHoursDoctorRouter)
app.include_router(doctorRouter)
app.include_router(areaRouter)
app.include_router(UserRouters)

@app.get("/")
def welcomeMsg():
   return {"Hello":"User"}