import uuid
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.recommendation import DoctorRecommendation
from app.models.diet import DietPlan, DietPlanItem
from app.repositories import patient_repo, diet_repo
from app.optimization.generator import DietPlanGenerator, InfeasibleDietError, recompute_plan_metrics
from app.schemas.diet import DietPlanOut, DietPlanItemOut


def serialize_plan(db: Session, plan: DietPlan) -> DietPlanOut:
    rows = diet_repo.plan_items_with_food(db, plan.id)
    items = [
        DietPlanItemOut(
            id=item.id, food_id=food.id, food_name=food.food_name, meal_type=item.meal_type,
            servings=item.servings, day_number=item.day_number,
            calories=round(food.calories * item.servings, 1), protein_g=round(food.protein_g * item.servings, 1),
            carbs_g=round(food.carbs_g * item.servings, 1), fat_g=round(food.fat_g * item.servings, 1),
        )
        for item, food in rows
    ]
    data = DietPlanOut.model_validate(plan)
    data.items = items
    return data


def generate_for_patient(db: Session, patient_id: uuid.UUID, days: int) -> DietPlan:
    patient = patient_repo.get_patient(db, patient_id)
    if not patient:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Patient not found")
    recommendation = (
        db.query(DoctorRecommendation)
        .filter(DoctorRecommendation.patient_id == patient_id, DoctorRecommendation.is_active.is_(True))
        .order_by(DoctorRecommendation.created_at.desc())
        .first()
    )
    if not recommendation:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "No active doctor recommendation exists for this patient")

    profile = patient_repo.get_profile(db, patient_id)
    generator = DietPlanGenerator(db)
    try:
        plan = generator.generate(
            patient_id=patient_id, recommendation=recommendation,
            allergies=profile.allergies if profile else [],
            food_restrictions=profile.food_restrictions if profile else [],
            liked_ids=profile.liked_food_ids if profile else [],
            disliked_ids=profile.disliked_food_ids if profile else [],
            days=days,
        )
    except InfeasibleDietError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, f"No feasible diet plan found: {exc}")
    return plan


def approve(db: Session, plan: DietPlan, doctor_id: uuid.UUID, note: str) -> DietPlan:
    if plan.status not in ("PENDING_REVIEW", "MODIFIED"):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Plan in status {plan.status} cannot be approved")
    for other in diet_repo.all_plans_for_patient(db, plan.patient_id):
        if other.id != plan.id and other.status == "APPROVED":
            other.status = "MODIFIED"
            db.add(other)
    plan.status = "APPROVED"
    plan.reviewed_by = doctor_id
    plan.doctor_note = note
    db.add(plan)
    db.commit()
    db.refresh(plan)
    return plan


def reject(db: Session, plan: DietPlan, doctor_id: uuid.UUID, note: str) -> DietPlan:
    if plan.status != "PENDING_REVIEW":
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Plan in status {plan.status} cannot be rejected")
    plan.status = "REJECTED"
    plan.reviewed_by = doctor_id
    plan.doctor_note = note
    db.add(plan)
    db.commit()
    db.refresh(plan)
    return plan


def modify(db: Session, plan: DietPlan, doctor_id: uuid.UUID, note: str, item_ids_to_remove: list[uuid.UUID]) -> DietPlan:
    if plan.status not in ("PENDING_REVIEW", "APPROVED"):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Plan in status {plan.status} cannot be modified")
    for item_id in item_ids_to_remove:
        item = db.get(DietPlanItem, item_id)
        if item and item.diet_plan_id == plan.id:
            db.delete(item)
    plan.status = "MODIFIED"
    plan.reviewed_by = doctor_id
    plan.doctor_note = note
    db.add(plan)
    db.flush()

    recommendation = db.get(DoctorRecommendation, plan.recommendation_id)
    profile = patient_repo.get_profile(db, plan.patient_id)
    return recompute_plan_metrics(
        db, plan, recommendation,
        liked_ids=profile.liked_food_ids if profile else [],
        disliked_ids=profile.disliked_food_ids if profile else [],
    )
