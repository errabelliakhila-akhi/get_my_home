"""Fill the database with sample data.

    python seed.py           adds sample data to an empty database
    python seed.py --reset   DELETES all tables first, then adds sample data
"""
import os
import sys
from datetime import datetime, timedelta

from sqlalchemy import select

from app.core.security import hash_password
from app.database import Base, SessionLocal, engine
from app.models import City, Favorite, Property, PropertyType, Role, User

# Demo accounts for local development only. Change before putting this online.
DEMO_PASSWORD = os.getenv("SEED_PASSWORD", "Demo@1234")

USERS = [
    ("Site Admin", "admin@getmyhome.com", "9000000001", Role.ADMIN),
    ("Priya Sharma", "priya@getmyhome.com", "9876543210", Role.USER),
    ("Rahul Mehta", "rahul@getmyhome.com", "9812345678", Role.USER),
]

CITIES = [
    ("Bengaluru", "Karnataka"), ("Mumbai", "Maharashtra"), ("Hyderabad", "Telangana"),
    ("Pune", "Maharashtra"), ("Chennai", "Tamil Nadu"), ("Delhi", "Delhi"),
]

TYPES = [
    ("Apartment", "A flat in a multi-storey building"),
    ("Independent House", "A standalone house on its own land"),
    ("Villa", "A premium house, often with a garden or pool"),
    ("Plot", "Open land ready for construction"),
    ("Studio", "A compact single-room home"),
]

PHOTO = "https://images.unsplash.com/photo-{}?w=1200&h=800&fit=crop&q=75"

# title, listing, price, beds, area, furnishing, locality, city, type, photo, owner (1 or 2), description
PROPERTIES = [
    ("Sunlit 2BHK near Indiranagar Metro", "RENT", 38000, 2, 1150, "SEMI_FURNISHED", "Indiranagar",
     "Bengaluru", "Apartment", "1493809842364-78817add7ffb", 1,
     "A bright corner flat with wooden flooring, wide windows and covered parking. Five minutes from the metro."),
    ("Garden Villa with Private Pool in Whitefield", "SALE", 32500000, 4, 3600, "FURNISHED", "Whitefield",
     "Bengaluru", "Villa", "1580587771525-78b9dba3b914", 2,
     "Contemporary villa in a gated community with a private pool, landscaped lawn and home office."),
    ("Sea Breeze 3BHK in Bandra West", "RENT", 145000, 3, 1650, "FURNISHED", "Bandra West",
     "Mumbai", "Apartment", "1560448204-e02f11c3d0e2", 1,
     "Spacious living and dining area with panoramic windows, modular kitchen and round-the-clock security."),
    ("Cosy Studio for Young Professionals", "RENT", 28000, 1, 420, "FURNISHED", "Powai",
     "Mumbai", "Studio", "1522708323590-d24dbb6b0267", 2,
     "Smartly planned studio with a kitchenette and study corner, close to the tech parks and lake."),
    ("Modern 4BHK Villa in Jubilee Hills", "SALE", 58000000, 4, 4800, "SEMI_FURNISHED", "Jubilee Hills",
     "Hyderabad", "Villa", "1613490493576-7fde63acd811", 1,
     "Double-height living room, infinity-style pool and terrace entertaining space on a quiet street."),
    ("Plant-filled 1BHK near HITEC City", "RENT", 22000, 1, 650, "FURNISHED", "Madhapur",
     "Hyderabad", "Apartment", "1502672260266-1c1ef2d93688", 2,
     "Warm, fully furnished home with plenty of natural light. Walk to offices and cafes."),
    ("Family House with Lawn in Koregaon Park", "SALE", 27500000, 3, 2900, "UNFURNISHED", "Koregaon Park",
     "Pune", "Independent House", "1570129477492-45c003edd2be", 1,
     "Classic home with a wrap-around porch, mature trees and a generous lawn."),
    ("New 2BHK Apartment in Hinjewadi", "SALE", 7800000, 2, 1020, "UNFURNISHED", "Hinjewadi",
     "Pune", "Apartment", "1545324418-cc1a3fa10c00", 2,
     "Newly completed tower with clubhouse, gym and children's play area. Ready to move in."),
    ("Elegant 3BHK in Adyar", "RENT", 55000, 3, 1580, "SEMI_FURNISHED", "Adyar",
     "Chennai", "Apartment", "1505691938895-1758d7feb511", 1,
     "Tastefully finished flat on a leafy avenue, near good schools and the beach."),
    ("Designer Home on ECR", "SALE", 19500000, 3, 2400, "SEMI_FURNISHED", "East Coast Road",
     "Chennai", "Independent House", "1600047509807-ba8f99d2cdde", 2,
     "Architect-designed house with timber accents, a neat garden and two car parks."),
    ("Open-plan Luxury Flat in Vasant Kunj", "RENT", 92000, 3, 2100, "FURNISHED", "Vasant Kunj",
     "Delhi", "Apartment", "1600607687939-ce8a6c25118c", 1,
     "Open living, dining and kitchen that flows to the balcony. Fully furnished."),
    ("Residential Plot near Devanahalli", "SALE", 6200000, 0, 2400, "UNFURNISHED", "Devanahalli",
     "Bengaluru", "Plot", "1500382017468-9049fed747ef", 2,
     "Approved residential plot with clear title, close to the airport corridor."),
    ("Hillside Timber Cottage in Baner", "RENT", 65000, 3, 2200, "FURNISHED", "Baner",
     "Pune", "Independent House", "1568605114967-8130f3a36994", 1,
     "A charming wooden cottage with a garden, warm lighting and views of the hills."),
    ("White Stone Villa with Pool in Gachibowli", "RENT", 185000, 4, 4100, "FURNISHED", "Gachibowli",
     "Hyderabad", "Villa", "1600596542815-ffad4c1539a9", 2,
     "Resort-style living with a large pool, sun deck and staff room."),
    ("Courtyard Residence in HSR Layout", "SALE", 21000000, 3, 2300, "SEMI_FURNISHED", "HSR Layout",
     "Bengaluru", "Independent House", "1600585154340-be6161a56a0c", 1,
     "Indoor-outdoor design built around an old tree, with a large family deck."),
    ("Poolside Retreat in Lonavala Road", "SALE", 24500000, 3, 3100, "FURNISHED", "Wakad",
     "Pune", "Villa", "1512917774080-9991f1c4c750", 2,
     "Single-level villa with glass walls, a plunge pool and palm garden."),
]


def seed(reset: bool = False) -> None:
    if reset:
        Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    with SessionLocal() as db:
        if db.scalar(select(User.id).limit(1)):
            print("The database already has data. Use 'python seed.py --reset' to start over.")
            return

        password = hash_password(DEMO_PASSWORD)
        users = [User(full_name=n, email=e, phone=p, role=r, hashed_password=password) for n, e, p, r in USERS]
        cities = {name: City(name=name, state=state) for name, state in CITIES}
        types = {name: PropertyType(name=name, description=text) for name, text in TYPES}
        db.add_all([*users, *cities.values(), *types.values()])

        now = datetime.now().replace(microsecond=0)
        listings = []
        for index, row in enumerate(PROPERTIES):
            title, listing, price, beds, area, furnishing, locality, city, kind, photo, owner, text = row
            listed_on = now - timedelta(days=index, hours=index)
            listings.append(Property(
                title=title, listing_type=listing, price=price, bedrooms=beds, area_sqft=area,
                furnishing=furnishing, locality=locality, city=cities[city], property_type=types[kind],
                image_url=PHOTO.format(photo), owner=users[owner], description=text,
                created_at=listed_on, updated_at=listed_on,
            ))
        db.add_all(listings)
        db.add_all([Favorite(user=users[1], property=listings[i]) for i in (1, 5)])
        db.commit()

    print(f"Added {len(USERS)} users, {len(CITIES)} cities, {len(TYPES)} types and {len(PROPERTIES)} properties.")
    print(f"Demo logins (password: {DEMO_PASSWORD}):")
    for _, email, _, role in USERS:
        print(f"  {role.value:<5} {email}")


if __name__ == "__main__":
    seed(reset="--reset" in sys.argv)
