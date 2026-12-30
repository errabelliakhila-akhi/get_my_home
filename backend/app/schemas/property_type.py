from pydantic import BaseModel, ConfigDict, Field


class PropertyTypeCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        json_schema_extra={"examples": [{"name": "Apartment", "description": "A flat in a multi-storey building"}]},
    )

    name: str = Field(min_length=2, max_length=100)
    description: str = Field(default="", max_length=500)


class PropertyTypeUpdate(PropertyTypeCreate):
    """PUT replaces the whole property type."""


class PropertyTypeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
