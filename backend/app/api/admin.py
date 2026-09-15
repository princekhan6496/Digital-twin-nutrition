from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import require_roles
from app.models.user import User
from app.models.audit import AuditLog
from app.models.ml import ModelVersion
from app.models.patient import Patient
from app.models.doctor import Doctor
from app.models.diet import DietPlan

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/users")
def list_users(user: User = Depends(require_roles("admin")), db: Session = Depends(get_db)):
    users = db.query(User).all()
    return [{"id": u.id, "email": u.email, "full_name": u.full_name, "role": u.role, "is_active": u.is_active} for u in users]


@router.get("/audit-logs")
def list_audit_logs(user: User = Depends(require_roles("admin")), db: Session = Depends(get_db)):
    logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(200).all()
    return [{"id": l.id, "actor_user_id": l.actor_user_id, "action": l.action, "entity_type": l.entity_type,
             "entity_id": l.entity_id, "details": l.details, "created_at": l.created_at} for l in logs]


@router.get("/model-versions")
def list_model_versions(user: User = Depends(require_roles("admin")), db: Session = Depends(get_db)):
    versions = db.query(ModelVersion).order_by(ModelVersion.created_at.desc()).all()
    return [{"id": v.id, "name": v.name, "version": v.version, "algorithm": v.algorithm, "mae": v.mae,
             "rmse": v.rmse, "r2": v.r2, "trained_on_samples": v.trained_on_samples, "is_active": v.is_active} for v in versions]


@router.get("/system-analytics")
def system_analytics(user: User = Depends(require_roles("admin")), db: Session = Depends(get_db)):
    return {
        "total_users": db.query(User).count(),
        "total_patients": db.query(Patient).count(),
        "total_doctors": db.query(Doctor).count(),
        "total_diet_plans": db.query(DietPlan).count(),
        "approved_diet_plans": db.query(DietPlan).filter(DietPlan.status == "APPROVED").count(),
        "pending_diet_plans": db.query(DietPlan).filter(DietPlan.status == "PENDING_REVIEW").count(),
    }
