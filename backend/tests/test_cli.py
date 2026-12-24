import pytest
from sqlalchemy import select

from app.models.user import User
from app.services.seed_service import create_super_admin


def test_create_super_admin(db):
    user = create_super_admin(db, "Root@Example.com", "Root Admin", "Str0ng-password!")
    assert user.email == "root@example.com"
    assert [r.name for r in user.roles] == ["Super Admin"]
    assert user.hashed_password != "Str0ng-password!"


def test_create_super_admin_duplicate_rejected(db):
    create_super_admin(db, "root@example.com", "Root Admin", "Str0ng-password!")
    with pytest.raises(ValueError):
        create_super_admin(db, "root@example.com", "Root Admin", "Str0ng-password!")
    assert len(db.scalars(select(User)).all()) == 1


def test_generate_secret_command(capsys):
    from app.cli import main
    assert main(["generate-secret"]) == 0
    assert len(capsys.readouterr().out.strip()) >= 48
