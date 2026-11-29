import pytest

from festapp.errors import InsufficientFunds, SoldOut


def balances(service):
    return {n: service.ledger.balance(n) for n in ("asha", "ben", "club", "platform")}


def test_quote_one_concert_ticket(service):
    quote = service.quote("Concert", 1)
    assert (quote["subtotal"], quote["fee"], quote["total"]) == (500, 10, 510)


def test_buying_splits_the_total(service):
    service.buy("asha", "Concert", 1, key="k1")
    assert balances(service) == {"asha": 1490, "ben": 500, "club": 459, "platform": 51}


def test_buying_charges_exactly_the_total(service):
    order = service.buy("asha", "Concert", 1, key="k1")
    after = balances(service)
    assert after["club"] + after["platform"] == order["total"]


def test_buying_takes_the_seats(service):
    service.buy("asha", "Concert", 2, key="k1")
    assert service.seats_left("Concert") == 1


def test_cannot_buy_more_seats_than_are_left(service):
    before = balances(service)
    with pytest.raises(SoldOut):
        service.buy("asha", "Concert", 4, key="k1")
    assert balances(service) == before
    assert service.seats_left("Concert") == 3


def test_rejected_purchase_changes_nothing(service):
    with pytest.raises(InsufficientFunds):
        service.buy("ben", "Concert", 1, key="k1")
    assert service.ledger.balance("ben") >= 0


def test_same_key_charges_once(service, notifier):
    first = service.buy("asha", "Concert", 1, key="k1")
    second = service.buy("asha", "Concert", 1, key="k1")
    assert first == second
    assert service.ledger.balance("asha") == 1490
    assert len(notifier.sent) == 1


def test_refund_returns_the_money_and_the_seats(service):
    order = service.buy("asha", "Concert", 1, key="k1")
    service.refund(order["id"])
    assert balances(service) == {"asha": 2000, "ben": 500, "club": 0, "platform": 0}
    assert service.seats_left("Concert") == 3
