"""Schemas shared by several resources."""
from pydantic import BaseModel


class ErrorDetail(BaseModel):
    field: str
    message: str


class ErrorBody(BaseModel):
    code: str
    message: str
    details: list[ErrorDetail] = []


class ErrorResponse(BaseModel):
    """Every error returned by the API has this shape."""

    error: ErrorBody


def error_responses(*codes: int) -> dict:
    """Document the error status codes an endpoint can return in Swagger."""
    descriptions = {
        400: "Bad request", 401: "Not logged in or invalid token", 403: "Not allowed",
        404: "Not found", 409: "Conflict", 422: "Validation failed",
    }
    return {code: {"model": ErrorResponse, "description": descriptions[code]} for code in codes}
