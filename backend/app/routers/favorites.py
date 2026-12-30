"""Saved properties of the logged-in user."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database import get_db
from app.models import Favorite, Property, User
from app.routers.properties import get_property_or_404
from app.schemas.common import error_responses
from app.schemas.property import PropertyResponse

router = APIRouter(prefix="/favorites", tags=["Favorites"])


def find_favorite(user_id: int, property_id: int, db: Session) -> Favorite | None:
    return db.scalar(select(Favorite).where(Favorite.user_id == user_id, Favorite.property_id == property_id))


@router.post(
    "/{property_id}", response_model=PropertyResponse, status_code=201,
    summary="Save a property", description="Add a property to my favorites.",
    responses=error_responses(401, 404, 409),
)
def add_favorite(property_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    prop = get_property_or_404(property_id, db)
    if find_favorite(user.id, property_id, db):
        raise HTTPException(409, "This property is already in your favorites")
    db.add(Favorite(user_id=user.id, property_id=property_id))
    db.commit()
    return prop


@router.get(
    "", response_model=list[PropertyResponse],
    summary="List my favorites", description="My saved properties, most recently saved first.",
    responses=error_responses(401),
)
def list_favorites(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = (
        select(Property)
        .join(Favorite, Favorite.property_id == Property.id)
        .where(Favorite.user_id == user.id)
        .order_by(Favorite.created_at.desc(), Favorite.id.desc())
    )
    return db.scalars(query).all()


@router.delete(
    "/{property_id}", status_code=204, response_model=None,
    summary="Remove from favorites", description="Remove a saved property.",
    responses=error_responses(401, 404),
)
def remove_favorite(property_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    favorite = find_favorite(user.id, property_id, db)
    if favorite is None:
        raise HTTPException(404, "This property is not in your favorites")
    db.delete(favorite)
    db.commit()
