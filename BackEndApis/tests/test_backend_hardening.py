import importlib
from types import SimpleNamespace

from fastapi import HTTPException
import pytest
from fastapi.testclient import TestClient
from jwt import InvalidTokenError

module_name="BackEndApis.FastApi"+chr(39)+"s.main"
app_module=importlib.import_module(module_name)
client=TestClient(app_module.app)


def test_root_and_security_headers():
    response=client.get("/")
    assert response.status_code==200
    assert response.headers["x-content-type-options"]=="nosniff"
    assert response.headers["x-frame-options"]=="DENY"
    assert response.headers["cache-control"]=="no-store"
    assert response.headers["x-request-id"]


def test_signup_rejects_short_password():
    response=client.post(
        "/login/sign_up",
        json={
            "Name":"Test Patient",
            "UserName":"test_patient",
            "email":"test_patient@example.com",
            "password_hash":"short",
        },
    )
    assert response.status_code==422
    assert response.json()["detail"]=="INVALID REQUEST"


def test_login_rejects_short_credentials():
    response=client.post(
        "/login/login",
        json={"username":"ab","password":"short"},
    )
    assert response.status_code==422
    assert response.json()["detail"]=="INVALID REQUEST"


def test_login_accepts_email_identifier_and_legacy_username_field():
    login_module=importlib.import_module(
        "BackEndApis.FastApi"+chr(39)+"s.APIS.Security.loginRouter"
    )
    email_login=login_module.LoginPage.model_validate({
        "identifier":"Patient@Example.com",
        "password":"long-enough-password",
    })
    legacy_login=login_module.LoginPage.model_validate({
        "username":"patient_user",
        "password":"long-enough-password",
    })

    assert email_login.identifier=="Patient@Example.com"
    assert legacy_login.identifier=="patient_user"


def test_signup_email_is_normalized_and_validated():
    response_models=importlib.import_module(
        "BackEndApis.FastApi"+chr(39)+"s.APIS.ResponseModel.ReponseModel"
    )
    signup=response_models.add_users_models.model_validate({
        "Name":"Test Patient",
        "UserName":"test_patient",
        "email":" Test.Patient@Example.com ",
        "password_hash":"long-enough-password",
    })

    assert signup.email=="test.patient@example.com"


def test_login_looks_up_email_case_insensitively():
    service_module=importlib.import_module(
        "BackEndApis.FastApi"+chr(39)+"s.APIS.DefaultServiceClasses.ServiceClass"
    )
    security_module=importlib.import_module(
        "BackEndApis.FastApi"+chr(39)+"s.APIS.Security.authprotection1"
    )
    account=SimpleNamespace(
        UserName="doctor_user",
        email="doctor@example.com",
        password_hash=security_module.generate_hashedpassword("correct-password"),
        role="doctor",
    )

    class FakeSession:
        def scalar(self,statement):
            return account

    result=service_module.login_correctOrnot(
        "DOCTOR@EXAMPLE.COM",
        "correct-password",
        FakeSession(),
    )

    assert result is account


def test_admin_doctor_profile_response_includes_email():
    doctor_module=importlib.import_module(
        "BackEndApis.FastApi"+chr(39)+"s.APIS.DoctorApis"
    )
    doctor=SimpleNamespace(
        id=4,
        user_id=9,
        name="Doctor Example",
        specialty="Cardiology",
        is_active=True,
        location="Main clinic",
    )

    class FakeResult:
        def all(self):
            return [(doctor,"doctor@example.com")]

    class FakeSession:
        def execute(self,statement):
            return FakeResult()

    result=doctor_module.get_all_doctors_admin(FakeSession())
    validated=doctor_module.getDoctorsAdminModel.model_validate(result[0])

    assert validated.email=="doctor@example.com"


def test_login_response_includes_email_and_canonical_username():
    jwt_module=importlib.import_module(
        "BackEndApis.FastApi"+chr(39)+"s.APIS.Security.JwtAuth"
    )
    response=jwt_module.AuthStandardsResponseModelLogin(
        access_token="test-token",
        expires_in=1800,
        role="patient",
        username="patient_user",
        email="patient@example.com",
    )

    assert response.username=="patient_user"
    assert response.email=="patient@example.com"

def test_jwt_requires_valid_signature_and_claims():
    jwt_module=importlib.import_module("BackEndApis.FastApi"+chr(39)+"s.APIS.Security.JwtAuth")
    token=jwt_module.generate_token("test_user")
    payload=jwt_module.jwt.decode(
        token,
        jwt_module.key,
        algorithms=[jwt_module.algorithim],
        issuer=jwt_module.jwt_issuer,
        audience=jwt_module.jwt_audience,
        options={"require":["sub","exp","iat","nbf","iss","aud"]},
    )
    assert payload["sub"]=="test_user"

    with pytest.raises(InvalidTokenError):
        jwt_module.jwt.decode(
            token+"tampered",
            jwt_module.key,
            algorithms=[jwt_module.algorithim],
            issuer=jwt_module.jwt_issuer,
            audience=jwt_module.jwt_audience,
        )


def test_password_hash_and_verification():
    security_module=importlib.import_module(
        "BackEndApis.FastApi"+chr(39)+"s.APIS.Security.authprotection1"
    )
    hashed=security_module.generate_hashedpassword("strong-test-password")
    assert isinstance(hashed,str)
    assert security_module.verifiypassword("strong-test-password",hashed)
    assert not security_module.verifiypassword("wrong-password",hashed)


def test_admin_activation_restores_inactive_doctor():
    doctor_module=importlib.import_module(
        "BackEndApis.FastApi"+chr(39)+"s.APIS.DoctorApis"
    )
    doctor=SimpleNamespace(id=12,is_active=False)

    class FakeSession:
        commits=0
        rollbacks=0

        def get(self,model,doctor_id):
            assert model is doctor_module.doctors
            return doctor if doctor_id==doctor.id else None

        def commit(self):
            self.commits+=1

        def rollback(self):
            self.rollbacks+=1

    session=FakeSession()
    result=doctor_module.activate_doctor(doctor.id,session)

    assert doctor.is_active is True
    assert result=={"doctor_id":12,"is_active":True,"detail":"DOCTOR ACTIVATED"}
    assert session.commits==1
    assert session.rollbacks==0


def test_legacy_doctor_deactivation_requires_future_appointment_reassignment(monkeypatch):
    doctor_module=importlib.import_module(
        "BackEndApis.FastApi"+chr(39)+"s.APIS.DoctorApis"
    )
    doctor=SimpleNamespace(id=12,is_active=True)
    session=SimpleNamespace(get=lambda model,doctor_id:doctor)
    monkeypatch.setattr(doctor_module,"future_appointments_for_doctor",lambda session,doctor_id:[object()])

    with pytest.raises(HTTPException) as exc_info:
        doctor_module.delete_doctor(doctor.id,session)

    assert exc_info.value.status_code==409
    assert doctor.is_active is True
