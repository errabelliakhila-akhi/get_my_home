"""All models are imported here so Base.metadata knows about every table."""
from app.models.city import City
from app.models.favorite import Favorite
from app.models.property import Furnishing, ListingType, Property
from app.models.property_type import PropertyType
from app.models.user import Role, User

__all__ = ["City", "Favorite", "Furnishing", "ListingType", "Property", "PropertyType", "Role", "User"]
