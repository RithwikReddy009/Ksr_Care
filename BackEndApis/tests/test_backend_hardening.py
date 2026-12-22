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
        json={"Name":"Test Patient","UserName":"test_patient","password_hash":"short"},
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
