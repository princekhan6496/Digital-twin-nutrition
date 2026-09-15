import uuid
from sqlalchemy.orm import Session
from app.models.audit import AuditLog


def log_action(db: Session, actor_user_id: uuid.UUID, action: str, entity_type: str, entity_id: str, details: dict | None = None):
    entry = AuditLog(actor_user_id=actor_user_id, action=action, entity_type=entity_type, entity_id=entity_id, details=details or {})
    db.add(entry)
    db.commit()
