"""Events, prices, the booking fee and the split between club and platform.

All amounts are whole rupees.
"""
from .errors import InvalidQuantity, UnknownEvent

EVENTS = {
    "Concert":   {"price": 500, "seats": 3},     # few seats, so selling out is easy to see
    "Hackathon": {"price": 200, "seats": 20},
    "Comedy":    {"price": 300, "seats": 40},
}

MAX_PER_ORDER = 4
FEE_PERCENT = 2        # booking fee paid by the buyer
CLUB_PERCENT = 90      # share of the total that goes to the organising club


def subtotal(event, quantity):
    if event not in EVENTS:
        raise UnknownEvent(event)
    if type(quantity) is not int or not 1 <= quantity <= MAX_PER_ORDER:
        raise InvalidQuantity(quantity)
    return EVENTS[event]["price"] * quantity


def booking_fee(amount):
    return amount * FEE_PERCENT // 100


def split_price(total):
    """Return (club share, platform share). The two always add up to total."""
    club = total * CLUB_PERCENT // 100
    platform = total * (100 - CLUB_PERCENT) // 100
    return club, platform
