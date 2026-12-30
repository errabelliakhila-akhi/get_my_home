"""Property listings: CRUD, search, filters, sorting and pagination."""
from enum import Enum
from math import ceil

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_optional_user
from app.database import get_db
from app.models import City, ListingType, Property, PropertyType, Role, User
from app.routers.cities import get_city_or_404
from app.routers.property_types import get_type_or_404
from app.schemas.common import error_responses
from app.schemas.property import (
    PropertyCreate, PropertyDetailResponse, PropertyListResponse, PropertyResponse, PropertyUpdate,
)
from app.schemas.user import OwnerContact

router = APIRouter(tags=["Properties"])


class SortBy(str, Enum):
    newest = "newest"
    price_asc = "price_asc"
    price_desc = "price_desc"


# id is added as a tie-breaker so pages never overlap
ORDERINGS = {
    SortBy.newest: (Property.created_at.desc(), Property.id.desc()),
    SortBy.price_asc: (Property.price.asc(), Property.id.asc()),
    SortBy.price_desc: (Property.price.desc(), Property.id.desc()),
}


class Paging:
    """Query parameters shared by every list of properties."""

    def __init__(
        self,
        sort_by: SortBy = SortBy.newest,
        page: int = Query(1, ge=1, le=100_000),
        limit: int = Query(9, ge=1, le=100),
    ):
        self.sort_by, self.page, self.limit = sort_by, page, limit


def paginate(db: Session, conditions: list, paging: Paging) -> dict:
    total = db.scalar(select(func.count(Property.id)).where(*conditions))
    items = db.scalars(
        select(Property)
        .where(*conditions)
        .order_by(*ORDERINGS[paging.sort_by])
        .offset((paging.page - 1) * paging.limit)
        .limit(paging.limit)
    ).all()
    return {
        "items": items, "total": total, "page": paging.page,
        "limit": paging.limit, "pages": ceil(total / paging.limit),
    }


def get_property_or_404(property_id: int, db: Session) -> Property:
    prop = db.get(Property, property_id)
    if prop is None:
        raise HTTPException(404, "Property not found")
    return prop


def get_own_property(property_id: int, user: User, db: Session) -> Property:
    """Load a property the user is allowed to change (their own, or any for an admin)."""
    prop = get_property_or_404(property_id, db)
    if prop.owner_id != user.id and user.role != Role.ADMIN:
        raise HTTPException(403, "You can only change your own listings")
    return prop


def check_references(data: dict, db: Session) -> None:
    """A listing must point to a city and a property type that exist."""
    if "city_id" in data and db.get(City, data["city_id"]) is None:
        raise HTTPException(400, "The selected city does not exist")
    if "property_type_id" in data and db.get(PropertyType, data["property_type_id"]) is None:
        raise HTTPException(400, "The selected property type does not exist")


def save_changes(prop: Property, data: dict, db: Session) -> Property:
    check_references(data, db)
    for field, value in data.items():
        setattr(prop, field, value)
    db.commit()
    db.refresh(prop)
    return prop


@router.post(
    "/properties", response_model=PropertyResponse, status_code=201,
    summary="Create a listing", description="Any logged-in user can list a property for rent or sale.",
    responses=error_responses(400, 401, 422),
)
def create_property(data: PropertyCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    prop = Property(owner_id=user.id)
    db.add(prop)
    return save_changes(prop, data.model_dump(), db)


@router.get(
    "/properties", response_model=PropertyListResponse,
    summary="Search and filter properties",
    description="Public. `q` partially matches the title or locality. All filters can be combined.",
    responses=error_responses(400, 422),
)
def list_properties(
    q: str | None = Query(None, max_length=100, description="Part of a title or locality"),
    listing_type: ListingType | None = None,
    city_id: int | None = None,
    property_type_id: int | None = None,
    min_price: float | None = Query(None, ge=0),
    max_price: float | None = Query(None, ge=0),
    bedrooms: int | None = Query(None, ge=0, description="Exact number of bedrooms"),
    paging: Paging = Depends(),
    db: Session = Depends(get_db),
):
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(400, "Minimum price cannot be higher than maximum price")

    conditions = []
    if q and q.strip():
        term = q.strip()
        conditions.append(or_(
            Property.title.icontains(term, autoescape=True),
            Property.locality.icontains(term, autoescape=True),
        ))
    if listing_type is not None:
        conditions.append(Property.listing_type == listing_type)
    if city_id is not None:
        conditions.append(Property.city_id == city_id)
    if property_type_id is not None:
        conditions.append(Property.property_type_id == property_type_id)
    if min_price is not None:
        conditions.append(Property.price >= min_price)
    if max_price is not None:
        conditions.append(Property.price <= max_price)
    if bedrooms is not None:
        conditions.append(Property.bedrooms == bedrooms)
    return paginate(db, conditions, paging)


@router.get(
    "/properties/{property_id}", response_model=PropertyDetailResponse,
    summary="Get one property",
    description="Includes city, type and owner. The owner's phone number is only shown to logged-in users.",
    responses=error_responses(404),
)
def get_property(property_id: int, user: User | None = Depends(get_optional_user), db: Session = Depends(get_db)):
    prop = get_property_or_404(property_id, db)
    owner = OwnerContact(id=prop.owner.id, full_name=prop.owner.full_name, phone=prop.owner.phone if user else None)
    return PropertyDetailResponse(**PropertyResponse.model_validate(prop).model_dump(), owner=owner)


@router.put(
    "/properties/{property_id}", response_model=PropertyResponse,
    summary="Replace a listing", description="Full update. Only the owner or an admin.",
    responses=error_responses(400, 401, 403, 404, 422),
)
def replace_property(
    property_id: int, data: PropertyCreate,
    user: User = Depends(get_current_user), db: Session = Depends(get_db),
):
    prop = get_own_property(property_id, user, db)
    return save_changes(prop, data.model_dump(), db)


@router.patch(
    "/properties/{property_id}", response_model=PropertyResponse,
    summary="Update part of a listing",
    description="Send only the fields to change, such as price or availability. Only the owner or an admin.",
    responses=error_responses(400, 401, 403, 404, 422),
)
def update_property(
    property_id: int, data: PropertyUpdate,
    user: User = Depends(get_current_user), db: Session = Depends(get_db),
):
    prop = get_own_property(property_id, user, db)
    return save_changes(prop, data.model_dump(exclude_unset=True), db)


@router.delete(
    "/properties/{property_id}", status_code=204, response_model=None,
    summary="Delete a listing", description="Only the owner or an admin. Saved favorites are removed too.",
    responses=error_responses(401, 403, 404),
)
def delete_property(property_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.delete(get_own_property(property_id, user, db))
    db.commit()


@router.get(
    "/cities/{city_id}/properties", response_model=PropertyListResponse,
    summary="Properties in a city", description="Sorted and paginated listings of one city.",
    responses=error_responses(404, 422),
)
def city_properties(city_id: int, paging: Paging = Depends(), db: Session = Depends(get_db)):
    get_city_or_404(city_id, db)
    return paginate(db, [Property.city_id == city_id], paging)


@router.get(
    "/property-types/{type_id}/properties", response_model=PropertyListResponse,
    summary="Properties of a type", description="Sorted and paginated listings of one property type.",
    responses=error_responses(404, 422),
)
def type_properties(type_id: int, paging: Paging = Depends(), db: Session = Depends(get_db)):
    get_type_or_404(type_id, db)
    return paginate(db, [Property.property_type_id == type_id], paging)


@router.get(
    "/users/me/properties", response_model=PropertyListResponse,
    summary="My listings", description="Listings created by the logged-in user.",
    responses=error_responses(401, 422),
)
def my_properties(paging: Paging = Depends(), user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return paginate(db, [Property.owner_id == user.id], paging)
