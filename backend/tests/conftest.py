"""Test setup: an isolated in-memory SQLite database. PostgreSQL is never touched."""
import os

# Must be set before the app is imported so settings never point at a real database.
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["SECRET_KEY"] = "test-secret-key-that-is-long-enough-1234567890"
os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"] = "30"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401,E402
from app.core.database import Base, get_db  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.main import app  # noqa: E402
from app.models.role import Role  # noqa: E402
from app.models.user import User  # noqa: E402
from app.services.seed_service import seed_roles_and_permissions  # noqa: E402

PASSWORD = "Passw0rd-Test1"


@pytest.fixture()
def engine():
    eng = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)

    @event.listens_for(eng, "connect")
    def _fk_on(dbapi_conn, _):
        dbapi_conn.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(eng)
    yield eng
    Base.metadata.drop_all(eng)
    eng.dispose()


@pytest.fixture()
def session_factory(engine):
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


@pytest.fixture()
def db(session_factory):
    with session_factory() as session:
        seed_roles_and_permissions(session)
        yield session


@pytest.fixture()
def client(db, session_factory):
    def _override():
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = _override
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def make_user(db):
    def _make(email: str, role: str | None = None, *, active: bool = True, password: str = PASSWORD) -> User:
        roles = list(db.scalars(select(Role).where(Role.name == role))) if role else []
        user = User(email=email, full_name=email.split("@")[0].title(),
                    hashed_password=hash_password(password), is_active=active, roles=roles)
        db.add(user)
        db.commit()
        return user

    return _make


@pytest.fixture()
def login(client):
    def _login(email: str, password: str = PASSWORD) -> dict[str, str]:
        res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
        assert res.status_code == 200, res.text
        return {"Authorization": f"Bearer {res.json()['access_token']}"}

    return _login


@pytest.fixture()
def admin_headers(make_user, login):
    make_user("admin@example.com", "Super Admin")
    return login("admin@example.com")


@pytest.fixture()
def role_id(client, admin_headers):
    roles = client.get("/api/v1/roles", headers=admin_headers).json()
    return {r["name"]: r["id"] for r in roles}


@pytest.fixture()
def perm_id(client, admin_headers):
    perms = client.get("/api/v1/permissions", headers=admin_headers).json()
    return {p["code"]: p["id"] for p in perms}
