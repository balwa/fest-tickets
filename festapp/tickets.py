"""Buying and refunding tickets."""
from . import pricing
from .errors import KeyReuse, SoldOut, UnknownOrder

CLUB = "club"
PLATFORM = "platform"


class PrintNotifier:
    def send(self, to, text):
        print(f"to {to}: {text}")


class TicketService:
    def __init__(self, ledger, notifier):
        self.ledger = ledger
        self.notifier = notifier
        self.orders = {}     # order id -> order
        self.sold = {event: 0 for event in pricing.EVENTS}
        self._by_key = {}    # idempotency key -> order id

    def seats_left(self, event):
        return pricing.EVENTS[event]["seats"] - self.sold[event]

    def quote(self, event, quantity):
        amount = pricing.subtotal(event, quantity)
        fee = pricing.booking_fee(amount)
        return {"event": event, "quantity": quantity, "subtotal": amount, "fee": fee,
                "total": amount + fee, "seats_left": self.seats_left(event)}

    def buy(self, buyer, event, quantity, key):
        """Charge the buyer once for this key and return the order."""
        if key in self._by_key:
            order = self.orders[self._by_key[key]]
            if (order["buyer"], order["event"], order["quantity"]) != (buyer, event, quantity):
                raise KeyReuse(key)
            return order
        quote = self.quote(event, quantity)
        if quantity > quote["seats_left"]:
            raise SoldOut(event)
        total = quote["total"]
        club_share, platform_share = pricing.split_price(total)
        # the ledger already rejects overdrafts, so no extra check is needed
        self.ledger.transfer(buyer, CLUB, club_share)
        self.ledger.transfer(buyer, PLATFORM, platform_share)
        self.sold[event] += quantity
        order = {"id": f"o{len(self.orders) + 1}", "buyer": buyer, "event": event,
                 "quantity": quantity, "total": total}
        self.orders[order["id"]] = order
        self.notifier.send(buyer, f"Order {order['id']}: {quantity} x {event} for {total} rupees")
        self._by_key[key] = order["id"]
        return order

    def refund(self, order_id):
        """Give the buyer their money back and free the seats."""
        if order_id not in self.orders:
            raise UnknownOrder(order_id)
        order = self.orders[order_id]
        club_share, platform_share = pricing.split_price(order["total"])
        self.ledger.transfer(CLUB, order["buyer"], club_share)
        self.ledger.transfer(PLATFORM, order["buyer"], platform_share)
        self.sold[order["event"]] -= order["quantity"]
        return order
