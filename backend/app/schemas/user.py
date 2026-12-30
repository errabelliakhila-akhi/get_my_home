from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models import Role


class UserRegister(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        json_schema_extra={"examples": [{
            "full_name": "Asha Verma", "email": "asha@example.com",
            "phone": "9876543210", "password": "Secret@123",
        }]},
    )

    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    phone: str = Field(pattern=r"^[6-9]\d{9}$", description="10-digit mobile number starting with 6-9")
    # bcrypt only reads the first 72 bytes of a password
    password: str = Field(min_length=8, max_length=72)

    @field_validator("password")
    @classmethod
    def password_fits_bcrypt(cls, value: str) -> str:
        if len(value.encode()) > 72:
            raise ValueError("Password is too long")
        return value


class UserLogin(BaseModel):
    model_config = ConfigDict(json_schema_extra={"examples": [{"email": "asha@example.com", "password": "Secret@123"}]})

    email: EmailStr
    password: str = Field(min_length=1, max_length=200)


class UserResponse(BaseModel):
    """Public profile. The hashed password is deliberately not listed here."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str
    phone: str
    role: Role
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class OwnerContact(BaseModel):
    id: int
    full_name: str
    phone: str | None = Field(description="Only returned to logged-in users")
