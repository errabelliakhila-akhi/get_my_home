"""Application entry point: creates the FastAPI app and registers everything."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from app import models  # noqa: F401  (registers the tables on Base)
from app.config import settings
from app.core.errors import register_exception_handlers
from app.database import Base, engine
from app.routers import auth, cities, favorites, properties, property_types

API_PREFIX = "/api/v1"

TAGS = [
    {"name": "Auth", "description": "Register, log in and view your profile"},
    {"name": "Cities", "description": "Cities where properties are listed (admin manages them)"},
    {"name": "Property Types", "description": "Apartment, Villa, Plot and so on (admin manages them)"},
    {"name": "Properties", "description": "Listings with search, filters, sorting and pagination"},
    {"name": "Favorites", "description": "Properties saved by the logged-in user"},
]


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(engine)  # create missing tables on startup
    yield


app = FastAPI(
    title="Get My Home API",
    version="1.0.0",
    description="REST API for finding homes to rent or buy.",
    openapi_tags=TAGS,
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)
register_exception_handlers(app)

for module in (auth, cities, property_types, properties, favorites):
    app.include_router(module.router, prefix=API_PREFIX)


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/docs")
