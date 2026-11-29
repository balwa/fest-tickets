class AppError(Exception):
    """Base class for every error the app raises on purpose."""

class UnknownAccount(AppError): pass
class InvalidAmount(AppError): pass
class InsufficientFunds(AppError): pass
class KeyReuse(AppError): pass
class UnknownEvent(AppError): pass
class InvalidQuantity(AppError): pass
class SoldOut(AppError): pass
class UnknownOrder(AppError): pass
