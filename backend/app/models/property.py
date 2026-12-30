import enum
from datetime import datetime

from sqlalchemy import Enum, ForeignKey, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class ListingType(str, enum.Enum):
    RENT = "RENT"
    SALE = "SALE"


class Furnishing(str, enum.Enum):
    FURNISHED = "FURNISHED"
    SEMI_FURNISHED = "SEMI_FURNISHED"
    UNFURNISHED = "UNFURNISHED"


class Property(Base):
    __tablename__ = "properties"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(150))
    description: Mapped[str] = mapped_column(Text, default="")
    listing_type: Mapped[ListingType] = mapped_column(Enum(ListingType), index=True)
    # Monthly rent for RENT, total price for SALE
    price: Mapped[float] = mapped_column(Numeric(14, 2, asdecimal=False), index=True)
    bedrooms: Mapped[int]
    area_sqft: Mapped[float] = mapped_column(Numeric(10, 2, asdecimal=False))
    furnishing: Mapped[Furnishing] = mapped_column(Enum(Furnishing))
    locality: Mapped[str] = mapped_column(String(150))
    image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    is_available: Mapped[bool] = mapped_column(default=True)

    city_id: Mapped[int] = mapped_column(ForeignKey("cities.id"), index=True)
    property_type_id: Mapped[int] = mapped_column(ForeignKey("property_types.id"), index=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)

    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())

    city = relationship("City", back_populates="properties", lazy="joined")
    property_type = relationship("PropertyType", back_populates="properties", lazy="joined")
    owner = relationship("User", back_populates="properties")
    favorites = relationship("Favorite", back_populates="property", cascade="all, delete-orphan")
