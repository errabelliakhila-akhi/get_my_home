from pydantic import BaseModel, ConfigDict, Field


class CityCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        json_schema_extra={"examples": [{"name": "Bengaluru", "state": "Karnataka"}]},
    )

    name: str = Field(min_length=2, max_length=100)
    state: str = Field(min_length=2, max_length=100)


class CityUpdate(CityCreate):
    """PUT replaces the whole city, so the fields match CityCreate."""


class CityResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    state: str
