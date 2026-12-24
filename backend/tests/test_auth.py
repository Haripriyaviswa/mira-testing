from datetime import timedelta

from sqlalchemy import select

from app.core.security import create_access_token, hash_password, verify_password
from app.models.audit_log import AuditLog
from tests.conftest import PASSWORD

API = "/api/v1"


def test_health_endpoint(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_successful_login_returns_jwt(client, make_user):
    make_user("doc@example.com", "Doctor")
    res = client.post(f"{API}/auth/login", json={"email": "doc@example.com", "password": PASSWORD})
    assert res.status_code == 200
    body = res.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"].count(".") == 2
    assert body["expires_in"] == 30 * 60
    assert "X-Request-ID" in res.headers


def test_login_email_is_case_insensitive(client, make_user):
    make_user("doc@example.com", "Doctor")
    res = client.post(f"{API}/auth/login", json={"email": "DOC@Example.com", "password": PASSWORD})
    assert res.status_code == 200


def test_invalid_password_rejected(client, make_user):
    make_user("doc@example.com", "Doctor")
    res = client.post(f"{API}/auth/login", json={"email": "doc@example.com", "password": "wrong-password"})
    assert res.status_code == 401
    assert res.json()["detail"] == "Invalid email or password"


def test_unknown_email_gives_same_error(client):
    res = client.post(f"{API}/auth/login", json={"email": "nobody@example.com", "password": PASSWORD})
    assert res.status_code == 401
    assert res.json()["detail"] == "Invalid email or password"


def test_inactive_user_cannot_login(client, make_user):
    make_user("off@example.com", "Doctor", active=False)
    res = client.post(f"{API}/auth/login", json={"email": "off@example.com", "password": PASSWORD})
    assert res.status_code == 401
    assert res.json()["code"] == "account_inactive"


def test_missing_token_rejected(client):
    res = client.get(f"{API}/auth/me")
    assert res.status_code == 401


def test_invalid_token_rejected(client):
    res = client.get(f"{API}/auth/me", headers={"Authorization": "Bearer not.a.token"})
    assert res.status_code == 401
    assert res.json()["code"] == "invalid_token"


def test_expired_token_rejected(client, make_user):
    user = make_user("doc@example.com", "Doctor")
    token = create_access_token(user.id, user.token_version, timedelta(seconds=-5))
    res = client.get(f"{API}/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 401
    assert res.json()["code"] == "token_expired"


def test_token_signed_with_other_key_rejected(client, make_user):
    import jwt
    user = make_user("doc@example.com", "Doctor")
    forged = jwt.encode({"sub": str(user.id), "tv": 0, "iat": 1, "exp": 9999999999}, "x" * 40, algorithm="HS256")
    res = client.get(f"{API}/auth/me", headers={"Authorization": f"Bearer {forged}"})
    assert res.status_code == 401


def test_current_user_returns_profile_and_permissions(client, make_user, login):
    make_user("doc@example.com", "Doctor")
    res = client.get(f"{API}/auth/me", headers=login("doc@example.com"))
    assert res.status_code == 200
    body = res.json()
    assert body["email"] == "doc@example.com"
    assert body["roles"][0]["name"] == "Doctor"
    assert "prescriptions.create" in body["permissions"]
    assert "users.manage" not in body["permissions"]
    assert "hashed_password" not in body


def test_deactivated_user_token_stops_working(client, make_user, login, admin_headers):
    target = make_user("doc@example.com", "Doctor")
    headers = login("doc@example.com")
    assert client.get(f"{API}/auth/me", headers=headers).status_code == 200
    res = client.patch(f"{API}/users/{target.id}/status", json={"is_active": False}, headers=admin_headers)
    assert res.status_code == 200
    assert client.get(f"{API}/auth/me", headers=headers).status_code == 401


def test_logout_revokes_token(client, make_user, login):
    make_user("doc@example.com", "Doctor")
    headers = login("doc@example.com")
    assert client.post(f"{API}/auth/logout", headers=headers).status_code == 200
    assert client.get(f"{API}/auth/me", headers=headers).status_code == 401


def test_change_password(client, make_user, login):
    make_user("doc@example.com", "Doctor")
    headers = login("doc@example.com")
    res = client.post(f"{API}/auth/change-password", headers=headers,
                      json={"current_password": PASSWORD, "new_password": "Brand-new-pass9"})
    assert res.status_code == 200
    # old token revoked, the returned token works
    assert client.get(f"{API}/auth/me", headers=headers).status_code == 401
    new_headers = {"Authorization": f"Bearer {res.json()['access_token']}"}
    assert client.get(f"{API}/auth/me", headers=new_headers).status_code == 200
    assert client.post(f"{API}/auth/login", json={"email": "doc@example.com", "password": PASSWORD}).status_code == 401
    assert client.post(f"{API}/auth/login", json={"email": "doc@example.com", "password": "Brand-new-pass9"}).status_code == 200


def test_change_password_wrong_current_and_weak_new(client, make_user, login):
    make_user("doc@example.com", "Doctor")
    headers = login("doc@example.com")
    bad = client.post(f"{API}/auth/change-password", headers=headers,
                      json={"current_password": "nope-nope-1", "new_password": "Brand-new-pass9"})
    assert bad.status_code == 400
    weak = client.post(f"{API}/auth/change-password", headers=headers,
                       json={"current_password": PASSWORD, "new_password": "short1"})
    assert weak.status_code == 422


def test_passwords_are_hashed_with_argon2():
    hashed = hash_password("Plain-text-pw1")
    assert hashed != "Plain-text-pw1"
    assert hashed.startswith("$argon2")
    assert verify_password("Plain-text-pw1", hashed)[0] is True
    assert verify_password("other", hashed)[0] is False


def test_login_events_are_audited(client, db, make_user):
    make_user("doc@example.com", "Doctor")
    client.post(f"{API}/auth/login", json={"email": "doc@example.com", "password": "bad-password-1"})
    client.post(f"{API}/auth/login", json={"email": "doc@example.com", "password": PASSWORD})
    actions = [a.action for a in db.scalars(select(AuditLog).order_by(AuditLog.id))]
    assert "auth.login_failed" in actions and "auth.login" in actions
    entry = db.scalars(select(AuditLog).where(AuditLog.action == "auth.login")).first()
    assert entry.correlation_id and entry.user_id
    assert "password" not in str(entry.details or {}).lower()


def test_audit_entries_are_immutable(db):
    import pytest
    entry = db.scalars(select(AuditLog)).first()
    from app.services import audit_service
    audit_service.record(db, action="test.entry")
    db.commit()
    entry = db.scalars(select(AuditLog).where(AuditLog.action == "test.entry")).one()
    entry.action = "tampered"
    with pytest.raises(RuntimeError):
        db.commit()
    db.rollback()
    db.delete(entry)
    with pytest.raises(RuntimeError):
        db.commit()
