"""initial schema"""
import uuid
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def ts_columns():
    return [
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
    ]


def upgrade():
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("email", sa.String(255), unique=True, nullable=False, index=True),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.Column("role", sa.String(20), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true()),
        *ts_columns(),
    )

    op.create_table(
        "doctors",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), unique=True, nullable=False),
        sa.Column("specialization", sa.String(255), server_default="Clinical Nutrition"),
        sa.Column("license_number", sa.String(100), server_default=""),
        *ts_columns(),
    )

    op.create_table(
        "patients",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), unique=True, nullable=False),
        sa.Column("doctor_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("doctors.id"), nullable=True),
        sa.Column("date_of_birth", sa.Date(), nullable=True),
        sa.Column("sex", sa.String(10), server_default="unspecified"),
        sa.Column("height_cm", sa.Float(), server_default="170.0"),
        *ts_columns(),
    )

    op.create_table(
        "patient_profiles",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("patient_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("patients.id"), unique=True, nullable=False),
        sa.Column("dietary_pattern", sa.String(30), server_default="omnivore"),
        sa.Column("allergies", postgresql.JSON(), server_default="[]"),
        sa.Column("food_restrictions", postgresql.JSON(), server_default="[]"),
        sa.Column("liked_food_ids", postgresql.JSON(), server_default="[]"),
        sa.Column("disliked_food_ids", postgresql.JSON(), server_default="[]"),
        sa.Column("activity_level", sa.String(20), server_default="moderate"),
        *ts_columns(),
    )

    op.create_table(
        "doctor_recommendations",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("patient_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("patients.id"), nullable=False),
        sa.Column("doctor_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("doctors.id"), nullable=False),
        sa.Column("calorie_target", sa.Float(), nullable=False),
        sa.Column("protein_min_g", sa.Float(), nullable=False),
        sa.Column("carb_min_g", sa.Float(), server_default="0"),
        sa.Column("carb_max_g", sa.Float(), server_default="1000"),
        sa.Column("fat_min_g", sa.Float(), server_default="0"),
        sa.Column("fat_max_g", sa.Float(), server_default="200"),
        sa.Column("fiber_min_g", sa.Float(), server_default="25"),
        sa.Column("sodium_max_mg", sa.Float(), server_default="2300"),
        sa.Column("sugar_max_g", sa.Float(), server_default="50"),
        sa.Column("dietary_pattern", sa.String(30), server_default="omnivore"),
        sa.Column("allergies", postgresql.JSON(), server_default="[]"),
        sa.Column("food_restrictions", postgresql.JSON(), server_default="[]"),
        sa.Column("avoid_sugary_drinks", sa.Boolean(), server_default=sa.false()),
        sa.Column("notes", sa.Text(), server_default=""),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true()),
        *ts_columns(),
    )

    op.create_table(
        "digital_twin_states",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("patient_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("patients.id"), nullable=False, index=True),
        sa.Column("weight_kg", sa.Float(), nullable=False),
        sa.Column("bmi", sa.Float(), nullable=False),
        sa.Column("bmr_kcal", sa.Float(), nullable=False),
        sa.Column("tdee_kcal", sa.Float(), nullable=False),
        sa.Column("avg_daily_calories_7d", sa.Float(), server_default="0"),
        sa.Column("avg_daily_protein_7d", sa.Float(), server_default="0"),
        sa.Column("avg_activity_minutes_7d", sa.Float(), server_default="0"),
        sa.Column("adherence_score_7d", sa.Float(), server_default="0"),
        sa.Column("nutritional_targets", postgresql.JSON(), server_default="{}"),
        sa.Column("predicted_state", postgresql.JSON(), server_default="{}"),
        sa.Column("actual_observation", postgresql.JSON(), server_default="{}"),
        sa.Column("change_reason", sa.String(255), nullable=False),
        sa.Column("is_current", sa.Boolean(), server_default=sa.true()),
        *ts_columns(),
    )

    op.create_table(
        "foods",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("food_name", sa.String(255), nullable=False, index=True),
        sa.Column("regional_name", sa.String(255), server_default=""),
        sa.Column("category", sa.String(100), nullable=False),
        sa.Column("serving_size_g", sa.Float(), nullable=False),
        sa.Column("calories", sa.Float(), nullable=False),
        sa.Column("protein_g", sa.Float(), nullable=False),
        sa.Column("carbs_g", sa.Float(), nullable=False),
        sa.Column("fat_g", sa.Float(), nullable=False),
        sa.Column("fiber_g", sa.Float(), server_default="0"),
        sa.Column("sugar_g", sa.Float(), server_default="0"),
        sa.Column("sodium_mg", sa.Float(), server_default="0"),
        sa.Column("micronutrients", postgresql.JSON(), server_default="{}"),
        sa.Column("vegetarian", sa.Boolean(), server_default=sa.true()),
        sa.Column("vegan", sa.Boolean(), server_default=sa.false()),
        sa.Column("allergens", postgresql.JSON(), server_default="[]"),
        sa.Column("cost_per_serving", sa.Float(), server_default="10.0"),
        sa.Column("source", sa.String(50), server_default="synthetic_demo"),
        sa.Column("meal_type", sa.String(20), server_default="any"),
        *ts_columns(),
    )

    op.create_table(
        "diet_plans",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("patient_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("patients.id"), nullable=False, index=True),
        sa.Column("recommendation_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("doctor_recommendations.id"), nullable=False),
        sa.Column("status", sa.String(20), server_default="PENDING_REVIEW"),
        sa.Column("nutrition_score", sa.Float(), server_default="0"),
        sa.Column("constraint_compliance", sa.Float(), server_default="0"),
        sa.Column("preference_score", sa.Float(), server_default="0"),
        sa.Column("diversity_score", sa.Float(), server_default="0"),
        sa.Column("cost_score", sa.Float(), server_default="0"),
        sa.Column("overall_score", sa.Float(), server_default="0"),
        sa.Column("total_calories", sa.Float(), server_default="0"),
        sa.Column("total_protein_g", sa.Float(), server_default="0"),
        sa.Column("total_carbs_g", sa.Float(), server_default="0"),
        sa.Column("total_fat_g", sa.Float(), server_default="0"),
        sa.Column("total_fiber_g", sa.Float(), server_default="0"),
        sa.Column("total_sodium_mg", sa.Float(), server_default="0"),
        sa.Column("explanations", postgresql.JSON(), server_default="[]"),
        sa.Column("doctor_note", sa.String(500), server_default=""),
        sa.Column("reviewed_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("doctors.id"), nullable=True),
        *ts_columns(),
    )

    op.create_table(
        "diet_plan_items",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("diet_plan_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("diet_plans.id"), nullable=False, index=True),
        sa.Column("food_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("foods.id"), nullable=False),
        sa.Column("meal_type", sa.String(20), nullable=False),
        sa.Column("servings", sa.Float(), nullable=False),
        sa.Column("day_number", sa.Integer(), server_default="1"),
        *ts_columns(),
    )

    op.create_table(
        "daily_food_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("patient_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("patients.id"), nullable=False, index=True),
        sa.Column("food_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("foods.id"), nullable=False),
        sa.Column("log_date", sa.Date(), nullable=False, index=True),
        sa.Column("meal_type", sa.String(20), nullable=False),
        sa.Column("servings", sa.Float(), nullable=False),
        *ts_columns(),
    )

    op.create_table(
        "weight_history",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("patient_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("patients.id"), nullable=False, index=True),
        sa.Column("log_date", sa.Date(), nullable=False, index=True),
        sa.Column("weight_kg", sa.Float(), nullable=False),
        *ts_columns(),
    )

    op.create_table(
        "activity_history",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("patient_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("patients.id"), nullable=False, index=True),
        sa.Column("log_date", sa.Date(), nullable=False, index=True),
        sa.Column("activity_minutes", sa.Integer(), nullable=False),
        sa.Column("activity_type", sa.String(50), server_default="general"),
        sa.Column("calories_burned", sa.Float(), server_default="0"),
        *ts_columns(),
    )

    op.create_table(
        "model_versions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("version", sa.String(50), nullable=False),
        sa.Column("algorithm", sa.String(100), nullable=False),
        sa.Column("mae", sa.Float(), server_default="0"),
        sa.Column("rmse", sa.Float(), server_default="0"),
        sa.Column("r2", sa.Float(), server_default="0"),
        sa.Column("trained_on_samples", sa.Integer(), server_default="0"),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true()),
        sa.Column("artifact_path", sa.String(255), nullable=False),
        *ts_columns(),
    )

    op.create_table(
        "predictions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("patient_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("patients.id"), nullable=False, index=True),
        sa.Column("model_version_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("model_versions.id"), nullable=False),
        sa.Column("horizon_days", sa.Integer(), nullable=False),
        sa.Column("predicted_weight_kg", sa.Float(), nullable=False),
        sa.Column("lower_bound_kg", sa.Float(), nullable=False),
        sa.Column("upper_bound_kg", sa.Float(), nullable=False),
        sa.Column("input_features", postgresql.JSON(), server_default="{}"),
        sa.Column("actual_weight_kg", sa.Float(), nullable=True),
        *ts_columns(),
    )

    op.create_table(
        "simulation_runs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("patient_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("patients.id"), nullable=False, index=True),
        sa.Column("scenario_name", sa.String(100), nullable=False),
        sa.Column("scenario_params", postgresql.JSON(), server_default="{}"),
        sa.Column("baseline_trajectory", postgresql.JSON(), server_default="[]"),
        sa.Column("scenario_trajectory", postgresql.JSON(), server_default="[]"),
        sa.Column("summary", postgresql.JSON(), server_default="{}"),
        *ts_columns(),
    )

    op.create_table(
        "audit_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("actor_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("action", sa.String(100), nullable=False),
        sa.Column("entity_type", sa.String(50), nullable=False),
        sa.Column("entity_id", sa.String(50), nullable=False),
        sa.Column("details", postgresql.JSON(), server_default="{}"),
        *ts_columns(),
    )


def downgrade():
    for table in [
        "audit_logs", "simulation_runs", "predictions", "model_versions", "activity_history", "weight_history",
        "daily_food_logs", "diet_plan_items", "diet_plans", "foods", "digital_twin_states", "doctor_recommendations",
        "patient_profiles", "patients", "doctors", "users",
    ]:
        op.drop_table(table)
