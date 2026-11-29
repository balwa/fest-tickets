"""Who has how much money. Amounts are whole rupees.

Promises:
  - money is conserved across transfers
  - no balance goes below zero
  - a rejected transfer changes nothing
  - a transfer sent again with the same key is applied once
The order of accounts() is not promised.
"""
from .errors import InsufficientFunds, InvalidAmount, KeyReuse, UnknownAccount


class Ledger:
    def __init__(self):
        self._balances = {}
        self._done = {}  # key -> (src, dst, amount)

    def open_account(self, name, initial=0):
        if initial < 0:
            raise InvalidAmount(initial)
        self._balances[name] = initial

    def accounts(self):
        return list(self._balances)

    def balance(self, name):
        if name not in self._balances:
            raise UnknownAccount(name)
        return self._balances[name]

    def transfer(self, src, dst, amount, key=None):
        if key is not None and key in self._done:
            if self._done[key] != (src, dst, amount):
                raise KeyReuse(key)
            return
        if amount <= 0:
            raise InvalidAmount(amount)
        if self.balance(src) < amount:
            raise InsufficientFunds(f"need {amount}, have {self.balance(src)}")
        self.balance(dst)  # the receiver must exist before money moves
        self._balances[src] -= amount
        self._balances[dst] += amount
        if key is not None:
            self._done[key] = (src, dst, amount)
