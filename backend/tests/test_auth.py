from tests.conftest import API

VALID = {"full_name": "Asha", "email": "Asha@Example.com", "phone": "9876543210", "password": "Secret@123"}


def test_register_login_me(client):
    created = client.post(f"{API}/auth/register", json={**VALID, "role": "ADMIN"})
    assert created.status_code == 201
    assert created.json()["role"] == "USER"  # nobody can register as admin
    assert "password" not in created.text

    token = client.post(f"{API}/auth/login", json={"email": "asha@example.com", "password": "Secret@123"}).json()
    me = client.get(f"{API}/auth/me", headers={"Authorization": f"Bearer {token['access_token']}"})
    assert me.status_code == 200 and me.json()["email"] == "asha@example.com"
    assert "password" not in me.text


def test_duplicate_email_is_409(client):
    client.post(f"{API}/auth/register", json=VALID)
    again = client.post(f"{API}/auth/register", json={**VALID, "email": "asha@example.com"})
    assert again.status_code == 409 and again.json()["error"]["code"] == "CONFLICT"


def test_invalid_input_is_422(client):
    response = client.post(f"{API}/auth/register", json={**VALID, "email": "bad", "phone": "123", "password": "short"})
    assert response.status_code == 422
    assert {d["field"] for d in response.json()["error"]["details"]} == {"email", "phone", "password"}


def test_bad_logins_are_401(client, user):
    for body in ({"email": "user@example.com", "password": "wrong-password"},
                 {"email": "nobody@example.com", "password": "Secret@123"},
                 {"email": "user@example.com", "password": "x" * 100}):
        assert client.post(f"{API}/auth/login", json=body).status_code == 401
    assert client.get(f"{API}/auth/me").status_code == 401
    assert client.get(f"{API}/auth/me", headers={"Authorization": "Bearer nonsense"}).status_code == 401
