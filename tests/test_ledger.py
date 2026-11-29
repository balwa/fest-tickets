import pytest

from festapp.errors import InsufficientFunds, InvalidAmount
from festapp.ledger import Ledger


@pytest.fixture
def ledger():
    book = Ledger()
    book.open_account("alice", 100)
    book.open_account("bob", 0)
    return book


def test_transfer_moves_money(ledger):
    ledger.transfer("alice", "bob", 40)
    assert (ledger.balance("alice"), ledger.balance("bob")) == (60, 40)


@pytest.mark.parametrize("amount, error", [
    (0, InvalidAmount), (-1, InvalidAmount), (101, InsufficientFunds)])
def test_rejected_transfer_changes_nothing(ledger, amount, error):
    with pytest.raises(error):
        ledger.transfer("alice", "bob", amount)
    assert (ledger.balance("alice"), ledger.balance("bob")) == (100, 0)


def test_same_key_applies_once(ledger):
    ledger.transfer("alice", "bob", 30, key="k1")
    ledger.transfer("alice", "bob", 30, key="k1")
    assert ledger.balance("alice") == 70
