# Get My Home

A full stack web app to find homes to **rent** or **buy**, and to list your own.
FastAPI + SQLAlchemy + MySQL on the backend, React (Vite) on the frontend.

![Home page](docs/screenshots/home.jpg)

## Features
- Browse, search and filter by city, type, rent/sale, price and bedrooms
- Sorting, pagination, grid and list views
- Register and log in with JWT; `USER` and `ADMIN` roles
- Add, edit, delete and mark your own listings unavailable, with a live preview
- Favorites; owner phone numbers visible only after login
- Compare up to 3 homes, EMI calculator, similar and recently viewed homes
- Light and dark themes; works on phones
- 25 documented REST endpoints ([API documentation](docs/API_DOCUMENTATION.md))

## Requirements
Python 3.11+, Node.js 20.19+ and MySQL 8 (or use SQLite for a quick try).

## Quick start (Windows)
```powershell
powershell -ExecutionPolicy Bypass -File start.ps1
```

## Manual setup
```powershell
# backend
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python setup_env.py      # writes .env and creates the MySQL database
python seed.py           # sample data
uvicorn app.main:app --reload

# frontend (second terminal)
cd frontend
npm install
npm run dev
```
- Website: http://localhost:5173
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Database
`setup_env.py` asks for your MySQL password. Press Enter without one to use a SQLite file instead.
You can also copy `backend/.env.example` to `backend/.env` and edit it yourself.
Tables are created on startup. To switch databases, run `setup_env.py` again, then `seed.py`.

## Demo accounts
Created by `seed.py`, password `Demo@1234` (set `SEED_PASSWORD` before seeding to change it).

| Role | Email |
|---|---|
| Admin | admin@getmyhome.com |
| User | priya@getmyhome.com |
| User | rahul@getmyhome.com |

These are for local use only. Change them before putting the app online.

Admin tasks (cities and property types) are done in Swagger UI: log in with `POST /auth/login`,
press **Authorize** and paste the token.

## Tests
```powershell
cd backend
pip install -r requirements-dev.txt
pytest
```
Tests use a temporary database. To run them on MySQL, set `TEST_DATABASE_URL` to an **empty**
database (its tables are dropped). `python generate_docs.py` rebuilds the API documentation.

## Screenshots
| Property list | Property detail |
|---|---|
| ![List](docs/screenshots/property-list.jpg) | ![Detail](docs/screenshots/property-detail.jpg) |

| List your property | Compare |
|---|---|
| ![Add](docs/screenshots/add-property.jpg) | ![Compare](docs/screenshots/compare.jpg) |

![Dark mode](docs/screenshots/home-dark.jpg)

## Project layout
```
backend/app/     main.py, config.py, database.py, models/, schemas/, routers/, core/
backend/         seed.py, setup_env.py, generate_docs.py, tests/
frontend/src/    pages/, components/, context/, services/, App.jsx, styles.css
docs/            API_DOCUMENTATION.md, screenshots/
```

Photos in the sample data are loaded from [Unsplash](https://unsplash.com); without internet a drawing is shown.
