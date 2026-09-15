import uuid
from datetime import date, timedelta
from sqlalchemy.orm import Session
from app.models.nutrition import Food
from app.models.logs import FoodLog, WeightLog, ActivityLog


def search_foods(db: Session, query: str | None, category: str | None, vegetarian: bool | None) -> list[Food]:
    q = db.query(Food)
    if query:
        q = q.filter(Food.food_name.ilike(f"%{query}%"))
    if category:
        q = q.filter(Food.category == category)
    if vegetarian is not None:
        q = q.filter(Food.vegetarian.is_(vegetarian))
    return q.limit(200).all()


def get_food(db: Session, food_id: uuid.UUID) -> Food | None:
    return db.get(Food, food_id)


def add_food_log(db: Session, **kwargs) -> FoodLog:
    log = FoodLog(**kwargs)
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


def add_weight_log(db: Session, **kwargs) -> WeightLog:
    log = WeightLog(**kwargs)
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


def add_activity_log(db: Session, **kwargs) -> ActivityLog:
    log = ActivityLog(**kwargs)
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


def weight_history(db: Session, patient_id: uuid.UUID, days: int = 180) -> list[WeightLog]:
    since = date.today() - timedelta(days=days)
    return (
        db.query(WeightLog)
        .filter(WeightLog.patient_id == patient_id, WeightLog.log_date >= since)
        .order_by(WeightLog.log_date)
        .all()
    )


def activity_history(db: Session, patient_id: uuid.UUID, days: int = 180) -> list[ActivityLog]:
    since = date.today() - timedelta(days=days)
    return (
        db.query(ActivityLog)
        .filter(ActivityLog.patient_id == patient_id, ActivityLog.log_date >= since)
        .order_by(ActivityLog.log_date)
        .all()
    )


def food_log_history(db: Session, patient_id: uuid.UUID, days: int = 30):
    since = date.today() - timedelta(days=days)
    return (
        db.query(FoodLog, Food)
        .join(Food, FoodLog.food_id == Food.id)
        .filter(FoodLog.patient_id == patient_id, FoodLog.log_date >= since)
        .order_by(FoodLog.log_date.desc())
        .all()
    )
