"""Command-line tools.

    python -m app.cli generate-secret   Print a random SECRET_KEY
    python -m app.cli init-db           Run migrations, then seed roles and permissions
    python -m app.cli seed              Seed roles and permissions only (idempotent)
    python -m app.cli create-superadmin Create a Super Admin (password is prompted)
"""
import argparse
import getpass
import secrets
import sys
from pathlib import Path

from sqlalchemy.exc import OperationalError


def cmd_generate_secret(_: argparse.Namespace) -> int:
    print(secrets.token_urlsafe(48))
    return 0


def cmd_init_db(args: argparse.Namespace) -> int:
    from alembic import command
    from alembic.config import Config

    root = Path(__file__).resolve().parent.parent
    cfg = Config(str(root / "alembic.ini"))
    cfg.set_main_option("script_location", str(root / "alembic"))
    print("Running database migrations...")
    command.upgrade(cfg, "head")
    return cmd_seed(args)


def cmd_seed(_: argparse.Namespace) -> int:
    from app.core.database import SessionLocal
    from app.services.seed_service import seed_roles_and_permissions

    with SessionLocal() as db:
        created = seed_roles_and_permissions(db)
    print(f"Seed complete: {created['permissions']} permissions and {created['roles']} roles created.")
    return 0


def cmd_create_superadmin(args: argparse.Namespace) -> int:
    from pydantic import TypeAdapter, EmailStr, ValidationError

    from app.core.database import SessionLocal
    from app.core.security import password_policy_errors
    from app.services.seed_service import create_super_admin

    email = args.email or input("Super Admin email: ").strip()
    try:
        email = str(TypeAdapter(EmailStr).validate_python(email))
    except ValidationError:
        print("Error: that is not a valid email address.", file=sys.stderr)
        return 1
    full_name = args.name or input("Full name: ").strip()
    if len(full_name) < 2:
        print("Error: full name is required.", file=sys.stderr)
        return 1

    password = getpass.getpass("Password: ")
    if password != getpass.getpass("Confirm password: "):
        print("Error: passwords do not match.", file=sys.stderr)
        return 1
    problems = password_policy_errors(password)
    if problems:
        print("Error: password needs " + ", ".join(problems) + ".", file=sys.stderr)
        return 1

    with SessionLocal() as db:
        try:
            user = create_super_admin(db, email, full_name, password)
        except (ValueError, RuntimeError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1
    print(f"Super Admin created: {user.email}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m app.cli", description="MediCare HMS admin tools")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("generate-secret", help="print a random SECRET_KEY").set_defaults(func=cmd_generate_secret)
    sub.add_parser("init-db", help="run migrations and seed roles/permissions").set_defaults(func=cmd_init_db)
    sub.add_parser("seed", help="seed roles/permissions (idempotent)").set_defaults(func=cmd_seed)
    sa = sub.add_parser("create-superadmin", help="create a Super Admin account")
    sa.add_argument("--email")
    sa.add_argument("--name")
    sa.set_defaults(func=cmd_create_superadmin)
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except OperationalError as exc:
        print(
            "Error: could not connect to the database. Check that PostgreSQL is running and "
            "DATABASE_URL in .env is correct.\n" + str(exc.orig).strip(),
            file=sys.stderr,
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
