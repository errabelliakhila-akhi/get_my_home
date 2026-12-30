from tests.conftest import API, listing

URL = f"{API}/properties"


def create(client, headers, master, **changes):
    response = client.post(URL, json=listing(master, **changes), headers=headers)
    assert response.status_code == 201, response.text
    return response.json()


def test_create_needs_login_and_valid_data(client, user, master):
    assert client.post(URL, json=listing(master)).status_code == 401
    for bad in ({"price": 0}, {"bedrooms": -1}, {"area_sqft": 0}, {"title": "abc"},
                {"listing_type": "LEASE"}, {"furnishing": "NONE"}, {"image_url": "javascript:alert(1)"}):
        assert client.post(URL, json=listing(master, **bad), headers=user).status_code == 422, bad
    assert client.post(URL, json=listing(master, city_id=999), headers=user).status_code == 400


def test_phone_hidden_from_visitors(client, user, master):
    prop = create(client, user, master)
    assert client.get(f"{URL}/{prop['id']}").json()["owner"]["phone"] is None
    assert client.get(f"{URL}/{prop['id']}", headers=user).json()["owner"]["phone"] == "9876543210"
    assert client.get(f"{URL}/999").status_code == 404


def test_only_owner_or_admin_can_change(client, user, other, admin, master):
    prop = create(client, user, master)
    item = f"{URL}/{prop['id']}"
    assert client.patch(item, json={"price": 1}, headers=other).status_code == 403
    assert client.put(item, json=listing(master), headers=other).status_code == 403
    assert client.delete(item, headers=other).status_code == 403

    patched = client.patch(item, json={"price": 25000, "is_available": False}, headers=user).json()
    assert patched["price"] == 25000 and patched["is_available"] is False
    assert patched["title"] == prop["title"]
    assert client.patch(item, json={"title": None}, headers=user).status_code == 422
    assert client.put(item, json=listing(master, title="Updated by admin"), headers=admin).status_code == 200
    assert client.delete(item, headers=admin).status_code == 204
    assert client.get(item).status_code == 404


def test_search_filters_sort_and_pages(client, user, master):
    create(client, user, master, title="Alpha flat", price=10000, bedrooms=1, locality="Baner")
    create(client, user, master, title="Beta house", price=30000, bedrooms=3, locality="Wakad")
    create(client, user, master, title="Gamma villa", price=9000000, listing_type="SALE", bedrooms=4)

    def titles(**params):
        response = client.get(URL, params=params)
        assert response.status_code == 200, response.text
        return [p["title"] for p in response.json()["items"]]

    assert titles(q="alp") == ["Alpha flat"]
    assert titles(q="wak") == ["Beta house"]
    assert titles(q="%") == []  # wildcards are treated as plain text
    assert titles(listing_type="SALE") == ["Gamma villa"]
    assert titles(min_price=20000, max_price=50000) == ["Beta house"]
    assert titles(bedrooms=1) == ["Alpha flat"]
    assert titles(city_id=999) == []
    assert titles(sort_by="price_asc") == ["Alpha flat", "Beta house", "Gamma villa"]
    assert titles(sort_by="price_desc") == ["Gamma villa", "Beta house", "Alpha flat"]
    assert titles()[0] == "Gamma villa"

    page = client.get(URL, params={"limit": 2, "page": 2}).json()
    assert (page["total"], page["pages"], len(page["items"])) == (3, 2, 1)
    assert client.get(URL, params={"min_price": 5, "max_price": 1}).status_code == 400
    assert client.get(URL, params={"limit": 500}).status_code == 422


def test_scoped_lists(client, user, other, master):
    create(client, user, master)
    assert client.get(f"{API}/cities/{master['city_id']}/properties").json()["total"] == 1
    assert client.get(f"{API}/property-types/{master['property_type_id']}/properties").json()["total"] == 1
    assert client.get(f"{API}/cities/999/properties").status_code == 404
    assert client.get(f"{API}/users/me/properties", headers=user).json()["total"] == 1
    assert client.get(f"{API}/users/me/properties", headers=other).json()["total"] == 0
