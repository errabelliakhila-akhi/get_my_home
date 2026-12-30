from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models import Furnishing, ListingType
from app.schemas.city import CityResponse
from app.schemas.property_type import PropertyTypeResponse
from app.schemas.user import OwnerContact

PROPERTY_EXAMPLE = {
    "title": "Sunny 2BHK near Indiranagar Metro",
    "description": "East facing flat with balcony and covered parking.",
    "listing_type": "RENT",
    "price": 32000,
    "bedrooms": 2,
    "area_sqft": 1150,
    "furnishing": "SEMI_FURNISHED",
    "locality": "Indiranagar",
    "image_url": "https://example.com/flat.jpg",
    "is_available": True,
    "city_id": 1,
    "property_type_id": 1,
}


def _check_image_url(value: str | None) -> str | None:
    """Accept web links and site-relative paths only (blocks javascript: and data: URLs)."""
    if value is None or value == "":
        return None
    if value.startswith(("http://", "https://")) or (value.startswith("/") and not value.startswith("//")):
        return value
    raise ValueError("image_url must start with http://, https:// or /")


class PropertyCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, json_schema_extra={"examples": [PROPERTY_EXAMPLE]})

    title: str = Field(min_length=5, max_length=150)
    description: str = Field(default="", max_length=5000)
    listing_type: ListingType
    price: float = Field(gt=0, le=999_999_999_999, description="Monthly rent, or sale price")
    bedrooms: int = Field(ge=0, le=50)
    area_sqft: float = Field(gt=0, le=99_999_999)
    furnishing: Furnishing
    locality: str = Field(min_length=2, max_length=150)
    image_url: str | None = Field(default=None, max_length=500)
    is_available: bool = True
    city_id: int = Field(gt=0)
    property_type_id: int = Field(gt=0)

    _image_url = field_validator("image_url")(_check_image_url)


class PropertyUpdate(BaseModel):
    """PATCH body: send only the fields you want to change."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        json_schema_extra={"examples": [{"price": 30000, "is_available": False}]},
    )

    title: str | None = Field(default=None, min_length=5, max_length=150)
    description: str | None = Field(default=None, max_length=5000)
    listing_type: ListingType | None = None
    price: float | None = Field(default=None, gt=0, le=999_999_999_999)
    bedrooms: int | None = Field(default=None, ge=0, le=50)
    area_sqft: float | None = Field(default=None, gt=0, le=99_999_999)
    furnishing: Furnishing | None = None
    locality: str | None = Field(default=None, min_length=2, max_length=150)
    image_url: str | None = Field(default=None, max_length=500)
    is_available: bool | None = None
    city_id: int | None = Field(default=None, gt=0)
    property_type_id: int | None = Field(default=None, gt=0)

    _image_url = field_validator("image_url")(_check_image_url)

    @field_validator(
        "title", "description", "listing_type", "price", "bedrooms", "area_sqft",
        "furnishing", "locality", "is_available", "city_id", "property_type_id",
    )
    @classmethod
    def not_null(cls, value):
        # A field may be left out, but only image_url may be cleared with null.
        if value is None:
            raise ValueError("This field cannot be null")
        return value


class PropertyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    listing_type: ListingType
    price: float
    bedrooms: int
    area_sqft: float
    furnishing: Furnishing
    locality: str
    image_url: str | None
    is_available: bool
    city: CityResponse
    property_type: PropertyTypeResponse
    owner_id: int
    created_at: datetime
    updated_at: datetime


class PropertyDetailResponse(PropertyResponse):
    owner: OwnerContact


class PropertyListResponse(BaseModel):
    items: list[PropertyResponse]
    total: int
    page: int
    limit: int
    pages: int
