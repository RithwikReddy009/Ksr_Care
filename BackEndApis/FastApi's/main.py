from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from .APIS.UserApis import router as UserRouters
from .APIS.Security.loginRouter import loginRouter
from .APIS.AreasApis import areaRouter
from .APIS.DoctorApis import doctorRouter
from .APIS.working_hoursADMIN import WorkingHoursAdminRouter
from .APIS.APIpatients_appoitments import Router
app=FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For production, replace "*" with your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(loginRouter)
app.include_router(Router)
app.include_router(WorkingHoursAdminRouter)
app.include_router(doctorRouter)
app.include_router(areaRouter)
app.include_router(UserRouters)

@app.get("/")
def welcomeMsg():
   return {"Hello":"User"}