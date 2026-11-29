from festapp.api import route


def test_quote(service):
    status, reply = route(service, "POST", "/api/quotes", {"event": "Concert", "quantity": 1})
    assert (status, reply["total"]) == (200, 510)


def test_unknown_event_is_a_client_error(service):
    status, reply = route(service, "POST", "/api/quotes", {"event": "Opera", "quantity": 1})
    assert (status, reply["error"]) == (400, "UnknownEvent")


def test_buying_returns_created(service):
    status, reply = route(service, "POST", "/api/orders", {
        "buyer": "asha", "event": "Concert", "quantity": 1, "idempotency_key": "k1"})
    assert (status, reply["total"]) == (201, 510)
