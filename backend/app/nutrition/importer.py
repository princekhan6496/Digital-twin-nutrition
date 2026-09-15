import csv
from sqlalchemy.orm import Session
from app.models.nutrition import Food


def import_csv(db: Session, csv_path: str) -> int:
    if db.query(Food).count() > 0:
        return 0
    count = 0
    with open(csv_path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            allergens = [a.strip() for a in row["allergens"].split(",") if a.strip()]
            food = Food(
                food_name=row["food_name"], regional_name=row["regional_name"], category=row["category"],
                serving_size_g=float(row["serving_size_g"]), calories=float(row["calories"]),
                protein_g=float(row["protein_g"]), carbs_g=float(row["carbs_g"]), fat_g=float(row["fat_g"]),
                fiber_g=float(row["fiber_g"]), sugar_g=float(row["sugar_g"]), sodium_mg=float(row["sodium_mg"]),
                vegetarian=row["vegetarian"].lower() == "true", vegan=row["vegan"].lower() == "true",
                allergens=allergens, cost_per_serving=float(row["cost_per_serving"]),
                meal_type=row["meal_type"], source=row["source"],
            )
            db.add(food)
            count += 1
    db.commit()
    return count
