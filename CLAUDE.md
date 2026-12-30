# Get My Home: Rent and Buy Property Platform (Python Full Stack)

> Use this file as the project brief for Claude Code in VS Code.
> Suggested use: save it as `CLAUDE.md` in the project root, then ask Claude Code:
> "Read CLAUDE.md and build the project phase by phase. Finish and test each phase before the next."

---

## 1. About the Project

**Get My Home** is a full stack web application where people can find a house to **rent** or a home to **buy**. Any registered user can list a property, and everyone can search, filter and view listings. Logged-in users can save favorites and see the owner's contact details.

The backend is a REST API built with FastAPI. A simple React frontend consumes the API. The project is aimed at a fresher level: clear structure, standard CRUD, filtering, validation, relational design and good API documentation.

### Problem it solves
- Renters and buyers waste time checking many sources for suitable homes.
- Small owners have no simple place to list a property.

### User roles
| Role | What they can do |
|---|---|
| Visitor | Browse, search and filter properties without logging in |
| User | Register, log in, add/edit/delete own listings, save favorites, view owner contact details |
| Admin | Everything a user can do, plus manage cities and property types, and delete any listing |

---

## 2. Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11+ |
| Backend framework | FastAPI |
| ORM | SQLAlchemy |
| Database | MySQL (driver: PyMySQL) |
| Data validation | Pydantic (request and response schemas) |
| API documentation | Swagger UI (`/docs`), ReDoc (`/redoc`), OpenAPI schema (`/openapi.json`) |
| Server | Uvicorn |
| Authentication | JWT (python-jose) with password hashing (passlib + bcrypt) |
| Config | python-dotenv (`.env` file) |
| Frontend | React (Vite) with Axios and React Router |
| Version control | Git and GitHub |

Core stack (same as the reference project): Python, FastAPI, SQLAlchemy, MySQL, Pydantic, Swagger/ReDoc/OpenAPI, Uvicorn. JWT and React are added to make it full stack.

---

## 3. Core Features

1. **City management**: create, view, update and delete cities (admin).
2. **Property type management**: create, view, update and delete types such as Apartment, Independent House, Villa, Plot (admin).
3. **Property management**: full CRUD on property listings.
4. **Listing type**: every property is either `RENT` or `SALE`.
5. **Search**: partial match on title or locality.
6. **Filters**: by city, property type, listing type, price range, bedrooms.
7. **Sorting and pagination**: price low to high, price high to low, newest first, `page` and `limit`.
8. **Favorites**: logged-in users can save and remove properties.
9. **Authentication**: register, login, JWT-protected endpoints, two roles (USER, ADMIN).
10. **Data validation**: Pydantic rejects missing or invalid inputs.
11. **Error handling**: clear JSON errors with correct HTTP status codes.
12. **API documentation**: Swagger, ReDoc, OpenAPI and a written `API_DOCUMENTATION.md`.

---

## 4. Database Design (MySQL, via SQLAlchemy models)

### Tables
**users**
- id (PK), full_name, email (unique), phone, hashed_password, role (`USER` / `ADMIN`), created_at

**cities**
- id (PK), name (unique), state

**property_types**
- id (PK), name (unique), description

**properties**
- id (PK), title, description, listing_type (`RENT` / `SALE`)
- price (monthly rent, or sale price)
- bedrooms, area_sqft, furnishing (`FURNISHED` / `SEMI_FURNISHED` / `UNFURNISHED`)
- locality, image_url, is_available
- city_id (FK to cities), property_type_id (FK to property_types), owner_id (FK to users)
- created_at, updated_at

**favorites**
- id (PK), user_id (FK), property_id (FK), created_at
- unique constraint on (user_id, property_id)

### Relationships
- One city has many properties (one-to-many).
- One property type has many properties (one-to-many).
- One user (owner) has many properties (one-to-many).
- Users and properties are many-to-many through favorites.

---

## 5. REST API Endpoints (25)

Base URL: `http://localhost:8000/api/v1`

### Auth (3)
| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a new user |
| POST | `/auth/login` | Login and receive a JWT token |
| GET | `/auth/me` | Get the current user's profile |

### Cities (5)
| Method | Endpoint | Description |
|---|---|---|
| POST | `/cities` | Create city (admin) |
| GET | `/cities` | List all cities |
| GET | `/cities/{id}` | Get a city |
| PUT | `/cities/{id}` | Update a city (admin) |
| DELETE | `/cities/{id}` | Delete a city (admin) |

### Property Types (5)
| Method | Endpoint | Description |
|---|---|---|
| POST | `/property-types` | Create type (admin) |
| GET | `/property-types` | List all types |
| GET | `/property-types/{id}` | Get a type |
| PUT | `/property-types/{id}` | Update a type (admin) |
| DELETE | `/property-types/{id}` | Delete a type (admin) |

### Properties (9)
| Method | Endpoint | Description |
|---|---|---|
| POST | `/properties` | Create a listing (logged-in user) |
| GET | `/properties` | List with search, filters, sorting and pagination |
| GET | `/properties/{id}` | Get one property with city, type and owner details |
| PUT | `/properties/{id}` | Full update (own listing or admin) |
| PATCH | `/properties/{id}` | Partial update, for example price or availability |
| DELETE | `/properties/{id}` | Delete (own listing or admin) |
| GET | `/cities/{id}/properties` | Properties in a city |
| GET | `/property-types/{id}/properties` | Properties of a type |
| GET | `/users/me/properties` | Logged-in user's own listings |

Query parameters for `GET /properties`:
`q` (partial match on title or locality), `listing_type`, `city_id`, `property_type_id`, `min_price`, `max_price`, `bedrooms`, `sort_by` (`price_asc`, `price_desc`, `newest`), `page`, `limit`

### Favorites (3)
| Method | Endpoint | Description |
|---|---|---|
| POST | `/favorites/{property_id}` | Save a property |
| GET | `/favorites` | List my favorites |
| DELETE | `/favorites/{property_id}` | Remove from favorites |

Contact details: the property detail response includes the owner's name and phone. Show the phone only to logged-in users.

All responses must be structured JSON with proper status codes: 200, 201, 204, 400, 401, 403, 404, 409, 422, 500.

---

## 6. Validation Rules (Pydantic)

- `price` must be greater than 0.
- `bedrooms` must be 0 or more; `area_sqft` must be greater than 0.
- `listing_type` must be `RENT` or `SALE`; `furnishing` must be one of the allowed values.
- `email` must be valid; `phone` must be a valid 10-digit number.
- Password must be at least 8 characters.
- `title` length 5 to 150 characters.
- Duplicate city name, property type name or email returns 409.
- Deleting a city or type that still has properties returns 409.
- Editing or deleting another user's listing returns 403 (admin excepted).
- Saving the same property as favorite twice returns 409.

---

## 7. Project Folder Structure

```
get_my_home/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app, CORS, router registration
│   │   ├── database.py          # engine, SessionLocal, Base, get_db
│   │   ├── config.py            # settings from .env
│   │   ├── models/              # SQLAlchemy models
│   │   ├── schemas/             # Pydantic schemas (Create, Update, Response)
│   │   ├── routers/             # auth, cities, property_types, properties, favorites
│   │   └── core/                # security.py (hashing, JWT), dependencies.py (auth, roles)
│   ├── seed.py                  # sample cities, types, users, properties
│   ├── requirements.txt
│   └── .env.example
├── frontend/                    # React (Vite)
│   └── src/
│       ├── pages/               # Home, PropertyList, PropertyDetail, Login, Register, AddEditProperty, MyListings, Favorites
│       ├── components/          # Navbar, PropertyCard, FilterBar, Pagination
│       ├── services/api.js      # Axios instance with JWT interceptor
│       └── App.jsx
├── docs/
│   └── API_DOCUMENTATION.md
├── README.md
└── CLAUDE.md
```

---

## 8. Frontend Pages (8)

1. **Home**: search bar, Rent/Buy toggle, city selector, latest listings.
2. **Property list**: filters, sorting, pagination, property cards.
3. **Property detail**: details, image, owner contact (for logged-in users), Save button.
4. **Register**.
5. **Login**.
6. **Add/Edit property**.
7. **My listings**: view, edit and delete own properties.
8. **Favorites**.

Keep the UI clean and responsive. Handle loading, empty and error states. Admin tasks (cities and property types) can be done through Swagger UI, so no admin page is needed.

---

## 9. API Documentation Requirements

- Give every endpoint a `summary`, `description`, `tags` and `response_model`.
- Add example request and response payloads in the Pydantic schemas.
- Confirm that Swagger UI at `/docs` and ReDoc at `/redoc` show all endpoints grouped by tag.
- Generate `docs/API_DOCUMENTATION.md` containing: overview, authentication guide, every endpoint with request and response examples, validation rules, error codes and a short frontend integration guide.

---

## 10. Build Instructions for Claude Code

Build in these phases. Run and test each phase before moving on, and keep the code simple and well commented, since the developer is a fresher.

**Phase 1: Backend setup**
- Create the structure, virtual environment and `requirements.txt` (fastapi, uvicorn, sqlalchemy, pymysql, pydantic, python-dotenv, python-jose, passlib[bcrypt], cryptography).
- Configure the MySQL connection from `.env`; create tables on startup.

**Phase 2: Master data**
- Models, schemas and CRUD endpoints for cities and property types.

**Phase 3: Properties**
- Property model, schemas, CRUD, search, filters, sorting and pagination.

**Phase 4: Authentication**
- Register, login, JWT, role checks and ownership checks; protect endpoints.

**Phase 5: Favorites**
- Add, list and remove favorites.

**Phase 6: Polish backend**
- Global exception handlers, consistent error format, seed script, Swagger/ReDoc metadata, `API_DOCUMENTATION.md`.

**Phase 7: Frontend**
- React pages listed above, connected to the API with Axios.

**Phase 8: Finish**
- README with setup steps and screenshots, and `.env.example`.

### Coding rules
- Use SQLAlchemy ORM only (no raw SQL), with separate Pydantic schemas for create, update and response.
- Use dependency injection (`Depends`) for the DB session and the current user.
- Never return the hashed password in any response.
- Keep each router file focused on one resource.
- Use environment variables for secrets; do not hardcode credentials.
- Explain each phase briefly when done and list how to run and test it.

### Run commands
```
# backend
cd backend
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload

# frontend
cd frontend
npm install
npm run dev
```
