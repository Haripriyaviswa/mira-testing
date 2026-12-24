API_HEALTH = "/health"


def test_valid_request_id_is_echoed_back(client):
    res = client.get(API_HEALTH, headers={"X-Request-ID": "abc-12345678"})
    assert res.headers["X-Request-ID"] == "abc-12345678"


def test_unsafe_request_id_is_replaced(client):
    res = client.get(API_HEALTH, headers={"X-Request-ID": "bad id with spaces!"})
    assert res.headers["X-Request-ID"] != "bad id with spaces!"
    assert len(res.headers["X-Request-ID"]) == 32


def test_request_id_is_generated_when_missing(client):
    res = client.get(API_HEALTH)
    assert len(res.headers["X-Request-ID"]) == 32