"""City management. Reading is public; changes need an admin."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.dependencies import require_admin
from app.database import get_db
from app.models import City, Property
from app.schemas.city import CityCreate, CityResponse, CityUpdate
from app.schemas.common import error_responses

router = APIRouter(prefix="/cities", tags=["Cities"])


def get_city_or_404(city_id: int, db: Session) -> City:
    city = db.get(City, city_id)
    if city is None:
        raise HTTPException(404, "City not found")
    return city


def check_name_is_free(name: str, db: Session, ignore_id: int | None = None) -> None:
    existing = db.scalar(select(City).where(func.lower(City.name) == name.lower()))
    if existing and existing.id != ignore_id:
        raise HTTPException(409, "A city with this name already exists")


@router.post(
    "", response_model=CityResponse, status_code=201,
    summary="Create a city", description="Admin only. City names must be unique.",
    dependencies=[Depends(require_admin)], responses=error_responses(401, 403, 409, 422),
)
def create_city(data: CityCreate, db: Session = Depends(get_db)):
    check_name_is_free(data.name, db)
    city = City(**data.model_dump())
    db.add(city)
    db.commit()
    db.refresh(city)
    return city


@router.get(
    "", response_model=list[CityResponse],
    summary="List all cities", description="All cities in alphabetical order.",
)
def list_cities(db: Session = Depends(get_db)):
    return db.scalars(select(City).order_by(City.name)).all()


@router.get(
    "/{city_id}", response_model=CityResponse,
    summary="Get a city", description="Return one city by its id.",
    responses=error_responses(404),
)
def get_city(city_id: int, db: Session = Depends(get_db)):
    return get_city_or_404(city_id, db)


@router.put(
    "/{city_id}", response_model=CityResponse,
    summary="Update a city", description="Admin only. Replaces the name and state.",
    dependencies=[Depends(require_admin)], responses=error_responses(401, 403, 404, 409, 422),
)
def update_city(city_id: int, data: CityUpdate, db: Session = Depends(get_db)):
    city = get_city_or_404(city_id, db)
    check_name_is_free(data.name, db, ignore_id=city.id)
    city.name, city.state = data.name, data.state
    db.commit()
    db.refresh(city)
    return city


@router.delete(
    "/{city_id}", status_code=204, response_model=None,
    summary="Delete a city", description="Admin only. Fails with 409 while the city still has properties.",
    dependencies=[Depends(require_admin)], responses=error_responses(401, 403, 404, 409),
)
def delete_city(city_id: int, db: Session = Depends(get_db)):
    city = get_city_or_404(city_id, db)
    if db.scalar(select(func.count(Property.id)).where(Property.city_id == city.id)):
        raise HTTPException(409, "This city still has properties and cannot be deleted")
    db.delete(city)
    db.commit()
