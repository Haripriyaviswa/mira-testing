"""Audit logging. Entries join the caller's transaction; the caller commits."""
from sqlalchemy.orm import Session

from app.core.request_context import get_client_ip, get_request_id
from app.models.audit_log import AuditLog


def record(
    db: Session,
    *,
    action: str,
    user_id: int | None = None,
    entity_type: str | None = None,
    entity_id: int | str | None = None,
    details: dict | None = None,
) -> None:
    """Add an audit entry. Never pass passwords, tokens or clinical details in `details`."""
    db.add(
        AuditLog(
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=str(entity_id) if entity_id is not None else None,
            details=details,
            ip_address=get_client_ip(),
            correlation_id=get_request_id(),
        )
    )
