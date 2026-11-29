"""HTTP API and static files, using only the Python standard library.

Run with:  python -m festapp.api
"""
import json
import pathlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock

from . import errors, pricing
from .ledger import Ledger
from .tickets import CLUB, PLATFORM, PrintNotifier, TicketService

STATIC = pathlib.Path(__file__).parent / "static"
TYPES = {".html": "text/html", ".js": "text/javascript", ".css": "text/css"}
STATUS = {errors.UnknownAccount: 404, errors.UnknownOrder: 404, errors.UnknownEvent: 400,
          errors.InvalidQuantity: 400, errors.InvalidAmount: 400,
          errors.InsufficientFunds: 409, errors.SoldOut: 409, errors.KeyReuse: 409}


def demo_service(notifier=None):
    """A service with the demo accounts."""
    ledger = Ledger()
    ledger.open_account("asha", 2000)
    ledger.open_account("ben", 500)
    ledger.open_account(CLUB, 0)       # the organising club
    ledger.open_account(PLATFORM, 0)
    return TicketService(ledger, notifier or PrintNotifier())


def route(service, method, path, body):
    """Turn one request into (status, reply). No network code here, so it is easy to test."""
    parts = path.strip("/").split("/")
    try:
        if method == "GET" and path == "/api/events":
            return 200, {"events": [{"name": name, "price": event["price"],
                                     "seats_left": service.seats_left(name)}
                                    for name, event in pricing.EVENTS.items()]}
        if method == "GET" and parts[:2] == ["api", "accounts"] and len(parts) == 3:
            return 200, {"name": parts[2], "balance": service.ledger.balance(parts[2])}
        if method == "POST" and path == "/api/quotes":
            return 200, service.quote(body["event"], body["quantity"])
        if method == "POST" and path == "/api/orders":
            order = service.buy(body["buyer"], body["event"], body["quantity"],
                                body["idempotency_key"])
            return 201, order
        if method == "POST" and parts[:2] == ["api", "orders"] and parts[3:] == ["refund"]:
            return 200, service.refund(parts[2])
        return 404, {"error": "NotFound"}
    except KeyError as missing:
        return 400, {"error": "MissingField", "field": str(missing).strip("'")}
    except errors.AppError as e:
        return STATUS[type(e)], {"error": type(e).__name__}


def make_server(port=8000, service=None):
    service = service or demo_service()
    lock = Lock()    # one request changes money at a time

    class Handler(BaseHTTPRequestHandler):
        def _send(self, status, data, kind="application/json"):
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _api(self, method, body=None):
            with lock:
                status, reply = route(service, method, self.path, body)
            self._send(status, json.dumps(reply).encode())

        def do_GET(self):
            if self.path.startswith("/api/"):
                return self._api("GET")
            name = "index.html" if self.path == "/" else self.path.lstrip("/")
            file = STATIC / name
            if file.parent == STATIC and file.is_file():
                return self._send(200, file.read_bytes(), TYPES.get(file.suffix, "text/plain"))
            self._send(404, b"not found", "text/plain")

        def do_POST(self):
            try:
                length = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(length) or b"{}")
                assert isinstance(body, dict)
            except (ValueError, AssertionError):
                return self._send(400, b'{"error": "BadJson"}')
            self._api("POST", body)

        def log_message(self, *args):
            pass

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


if __name__ == "__main__":
    print("Open http://127.0.0.1:8000")
    make_server().serve_forever()
