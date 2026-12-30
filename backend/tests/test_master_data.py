import pytest

from tests.conftest import API, listing

RESOURCES = [
    ("cities", {"name": "Delhi", "state": "Delhi"}),
    ("property-types", {"name": "Plot", "description": "Land"}),
]


@pytest.mark.parametrize("path,body", RESOURCES)
def test_crud(client, admin, user, path, body):
    url = f"{API}/{path}"
    assert client.post(url, json=body).status_code == 401
    assert client.post(url, json=body, headers=user).status_code == 403

    created = client.post(url, json=body, headers=admin)
    assert created.status_code == 201
    item = f"{url}/{created.json()['id']}"

    assert client.post(url, json={**body, "name": body["name"].upper()}, headers=admin).status_code == 409
    assert len(client.get(url).json()) == 1
    assert client.get(item).status_code == 200
    assert client.put(item, json={**body, "name": "Renamed"}, headers=admin).json()["name"] == "Renamed"
    assert client.delete(item, headers=user).status_code == 403
    assert client.delete(item, headers=admin).status_code == 204
    assert client.get(item).status_code == 404


def test_cannot_delete_city_or_type_in_use(client, admin, user, master):
    client.post(f"{API}/properties", json=listing(master), headers=user)
    assert client.delete(f"{API}/cities/{master['city_id']}", headers=admin).status_code == 409
    assert client.delete(f"{API}/property-types/{master['property_type_id']}", headers=admin).status_code == 409
