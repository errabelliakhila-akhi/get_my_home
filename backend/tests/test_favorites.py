from tests.conftest import API, listing

URL = f"{API}/favorites"


def test_favorites_flow(client, user, other, master):
    prop = client.post(f"{API}/properties", json=listing(master), headers=user).json()
    item = f"{URL}/{prop['id']}"

    assert client.post(item).status_code == 401
    assert client.post(item, headers=other).status_code == 201
    assert client.post(item, headers=other).status_code == 409
    assert client.post(f"{URL}/999", headers=other).status_code == 404
    assert [p["id"] for p in client.get(URL, headers=other).json()] == [prop["id"]]
    assert client.get(URL, headers=user).json() == []
    assert client.delete(item, headers=other).status_code == 204
    assert client.delete(item, headers=other).status_code == 404


def test_deleting_property_removes_favorites(client, user, other, master):
    prop = client.post(f"{API}/properties", json=listing(master), headers=user).json()
    client.post(f"{URL}/{prop['id']}", headers=other)
    assert client.delete(f"{API}/properties/{prop['id']}", headers=user).status_code == 204
    assert client.get(URL, headers=other).json() == []


def test_documentation_lists_25_endpoints(client):
    paths = client.get("/openapi.json").json()["paths"]
    operations = [op for methods in paths.values() for op in methods.values()]
    assert len(operations) == 25
    assert all(op.get("summary") and op.get("description") and op.get("tags") for op in operations)
    assert client.get("/docs").status_code == 200 and client.get("/redoc").status_code == 200
