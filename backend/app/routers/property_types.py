"""Property type management. Reading is public; changes need an admin."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.dependencies import require_admin
from app.database import get_db
from app.models import Property, PropertyType
from app.schemas.common import error_responses
from app.schemas.property_type import PropertyTypeCreate, PropertyTypeResponse, PropertyTypeUpdate

router = APIRouter(prefix="/property-types", tags=["Property Types"])


def get_type_or_404(type_id: int, db: Session) -> PropertyType:
    property_type = db.get(PropertyType, type_id)
    if property_type is None:
        raise HTTPException(404, "Property type not found")
    return property_type


def check_name_is_free(name: str, db: Session, ignore_id: int | None = None) -> None:
    existing = db.scalar(select(PropertyType).where(func.lower(PropertyType.name) == name.lower()))
    if existing and existing.id != ignore_id:
        raise HTTPException(409, "A property type with this name already exists")


@router.post(
    "", response_model=PropertyTypeResponse, status_code=201,
    summary="Create a property type", description="Admin only. Type names must be unique.",
    dependencies=[Depends(require_admin)], responses=error_responses(401, 403, 409, 422),
)
def create_type(data: PropertyTypeCreate, db: Session = Depends(get_db)):
    check_name_is_free(data.name, db)
    property_type = PropertyType(**data.model_dump())
    db.add(property_type)
    db.commit()
    db.refresh(property_type)
    return property_type


@router.get(
    "", response_model=list[PropertyTypeResponse],
    summary="List all property types", description="All property types in alphabetical order.",
)
def list_types(db: Session = Depends(get_db)):
    return db.scalars(select(PropertyType).order_by(PropertyType.name)).all()


@router.get(
    "/{type_id}", response_model=PropertyTypeResponse,
    summary="Get a property type", description="Return one property type by its id.",
    responses=error_responses(404),
)
def get_type(type_id: int, db: Session = Depends(get_db)):
    return get_type_or_404(type_id, db)


@router.put(
    "/{type_id}", response_model=PropertyTypeResponse,
    summary="Update a property type", description="Admin only. Replaces the name and description.",
    dependencies=[Depends(require_admin)], responses=error_responses(401, 403, 404, 409, 422),
)
def update_type(type_id: int, data: PropertyTypeUpdate, db: Session = Depends(get_db)):
    property_type = get_type_or_404(type_id, db)
    check_name_is_free(data.name, db, ignore_id=property_type.id)
    property_type.name, property_type.description = data.name, data.description
    db.commit()
    db.refresh(property_type)
    return property_type


@router.delete(
    "/{type_id}", status_code=204, response_model=None,
    summary="Delete a property type", description="Admin only. Fails with 409 while properties use this type.",
    dependencies=[Depends(require_admin)], responses=error_responses(401, 403, 404, 409),
)
def delete_type(type_id: int, db: Session = Depends(get_db)):
    property_type = get_type_or_404(type_id, db)
    if db.scalar(select(func.count(Property.id)).where(Property.property_type_id == property_type.id)):
        raise HTTPException(409, "This property type still has properties and cannot be deleted")
    db.delete(property_type)
    db.commit()
