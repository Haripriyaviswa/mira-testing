API = "/api/v1"


def new_user(**overrides):
    body = {"email": "new.user@example.com", "full_name": "New User",
            "password": "Str0ng-password!", "role_ids": []}
    body.update(overrides)
    return body


def test_admin_creates_user_and_lists(client, admin_headers, role_id):
    res = client.post(f"{API}/users", json=new_user(role_ids=[role_id["Receptionist"]]), headers=admin_headers)
    assert res.status_code == 201
    body = res.json()
    assert body["email"] == "new.user@example.com"
    assert [r["name"] for r in body["roles"]] == ["Receptionist"]
    assert "password" not in body and "hashed_password" not in body

    listing = client.get(f"{API}/users", headers=admin_headers).json()
    assert listing["total"] == 2
    assert {u["email"] for u in listing["items"]} == {"admin@example.com", "new.user@example.com"}


def test_created_user_can_login(client, admin_headers, role_id):
    client.post(f"{API}/users", json=new_user(role_ids=[role_id["Doctor"]]), headers=admin_headers)
    res = client.post(f"{API}/auth/login", json={"email": "new.user@example.com", "password": "Str0ng-password!"})
    assert res.status_code == 200


def test_duplicate_email_rejected_case_insensitively(client, admin_headers):
    assert client.post(f"{API}/users", json=new_user(), headers=admin_headers).status_code == 201
    dup = client.post(f"{API}/users", json=new_user(email="NEW.USER@example.com"), headers=admin_headers)
    assert dup.status_code == 409
    assert dup.json()["code"] == "email_taken"


def test_weak_password_and_bad_email_rejected(client, admin_headers):
    assert client.post(f"{API}/users", json=new_user(password="short"), headers=admin_headers).status_code == 422
    assert client.post(f"{API}/users", json=new_user(password="onlyletterspassword"), headers=admin_headers).status_code == 422
    assert client.post(f"{API}/users", json=new_user(email="not-an-email"), headers=admin_headers).status_code == 422


def test_unknown_role_rejected(client, admin_headers):
    res = client.post(f"{API}/users", json=new_user(role_ids=[9999]), headers=admin_headers)
    assert res.status_code == 400


def test_unauthorized_user_cannot_create_or_list(client, make_user, login):
    make_user("doc@example.com", "Doctor")
    headers = login("doc@example.com")
    assert client.post(f"{API}/users", json=new_user(), headers=headers).status_code == 403
    assert client.get(f"{API}/users", headers=headers).status_code == 403
    assert client.get(f"{API}/users/1", headers=headers).status_code == 403


def test_anonymous_cannot_create_users(client):
    assert client.post(f"{API}/users", json=new_user()).status_code == 401


def test_no_public_registration_endpoint(client):
    assert client.post(f"{API}/auth/register", json=new_user()).status_code in (404, 405)


def test_pagination_search_and_filters(client, admin_headers, role_id):
    for i in range(5):
        client.post(f"{API}/users", json=new_user(email=f"nurse{i}@example.com", full_name=f"Nurse {i}",
                                                  role_ids=[role_id["Nurse"]]), headers=admin_headers)
    page = client.get(f"{API}/users?page=2&page_size=2", headers=admin_headers).json()
    assert page["total"] == 6 and page["pages"] == 3 and len(page["items"]) == 2
    found = client.get(f"{API}/users?search=nurse3", headers=admin_headers).json()
    assert found["total"] == 1
    by_role = client.get(f"{API}/users?role_id={role_id['Nurse']}", headers=admin_headers).json()
    assert by_role["total"] == 5
    assert client.get(f"{API}/users?page_size=1000", headers=admin_headers).status_code == 422


def test_update_user_and_role_assignment(client, admin_headers, role_id):
    created = client.post(f"{API}/users", json=new_user(), headers=admin_headers).json()
    res = client.patch(f"{API}/users/{created['id']}", headers=admin_headers,
                       json={"full_name": "Renamed Person", "role_ids": [role_id["Pharmacist"], role_id["Nurse"]]})
    assert res.status_code == 200
    assert res.json()["full_name"] == "Renamed Person"
    assert {r["name"] for r in res.json()["roles"]} == {"Pharmacist", "Nurse"}


def test_get_missing_user_404(client, admin_headers):
    assert client.get(f"{API}/users/12345", headers=admin_headers).status_code == 404


def test_status_toggle(client, admin_headers):
    created = client.post(f"{API}/users", json=new_user(), headers=admin_headers).json()
    off = client.patch(f"{API}/users/{created['id']}/status", json={"is_active": False}, headers=admin_headers)
    assert off.json()["is_active"] is False
    on = client.patch(f"{API}/users/{created['id']}/status", json={"is_active": True}, headers=admin_headers)
    assert on.json()["is_active"] is True
