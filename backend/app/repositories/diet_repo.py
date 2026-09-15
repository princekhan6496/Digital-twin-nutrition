import uuid
from sqlalchemy.orm import Session
from app.models.diet import DietPlan, DietPlanItem
from app.models.nutrition import Food


def get_plan(db: Session, plan_id: uuid.UUID) -> DietPlan | None:
    return db.get(DietPlan, plan_id)


def current_plan_for_patient(db: Session, patient_id: uuid.UUID) -> DietPlan | None:
    return (
        db.query(DietPlan)
        .filter(DietPlan.patient_id == patient_id, DietPlan.status == "APPROVED")
        .order_by(DietPlan.created_at.desc())
        .first()
    )


def pending_plans_for_doctor(db: Session, patient_ids: list[uuid.UUID]) -> list[DietPlan]:
    if not patient_ids:
        return []
    return (
        db.query(DietPlan)
        .filter(DietPlan.patient_id.in_(patient_ids), DietPlan.status == "PENDING_REVIEW")
        .order_by(DietPlan.created_at.desc())
        .all()
    )


def plan_items_with_food(db: Session, plan_id: uuid.UUID):
    return (
        db.query(DietPlanItem, Food)
        .join(Food, DietPlanItem.food_id == Food.id)
        .filter(DietPlanItem.diet_plan_id == plan_id)
        .all()
    )


def all_plans_for_patient(db: Session, patient_id: uuid.UUID) -> list[DietPlan]:
    return db.query(DietPlan).filter(DietPlan.patient_id == patient_id).order_by(DietPlan.created_at.desc()).all()
