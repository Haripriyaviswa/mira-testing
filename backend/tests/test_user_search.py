API = "/api/v1"


def _create(client, headers, email):
    res = client.post(
        f"{API}/users",
        headers=headers,
        json={"email": email, "full_name": "Search Test", "password": "Str0ng-password!"},
    )
    assert res.status_code == 201


def test_search_treats_underscore_literally(client, admin_headers):
    _create(client, admin_headers, "a_b@example.com")
    _create(client, admin_headers, "axb@example.com")
    found = client.get(f"{API}/users?search=a_b", headers=admin_headers).json()
    assert [u["email"] for u in found["items"]] == ["a_b@example.com"]


def test_search_treats_percent_literally(client, admin_headers):
    _create(client, admin_headers, "plain@example.com")
    found = client.get(f"{API}/users?search=%25", headers=admin_headers).json()
    assert found["total"] == 0


def test_page_must_be_positive(client, admin_headers):
    assert client.get(f"{API}/users?page=0", headers=admin_headers).status_code == 422


def test_page_size_upper_bound(client, admin_headers):
    assert client.get(f"{API}/users?page_size=101", headers=admin_headers).status_code == 422
    assert client.get(f"{API}/users?page_size=100", headers=admin_headers).status_code == 200