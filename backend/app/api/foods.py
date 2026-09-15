from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.repositories import nutrition_repo
from app.schemas.nutrition import FoodOut

router = APIRouter(prefix="/api/foods", tags=["foods"])


@router.get("/search", response_model=list[FoodOut])
def search(q: str | None = None, category: str | None = None, vegetarian: bool | None = None,
           user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return nutrition_repo.search_foods(db, q, category, vegetarian)
