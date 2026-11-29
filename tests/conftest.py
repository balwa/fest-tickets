import pytest

from festapp.api import demo_service


class SpyNotifier:
    def __init__(self):
        self.sent = []

    def send(self, to, text):
        self.sent.append((to, text))


@pytest.fixture
def notifier():
    return SpyNotifier()


@pytest.fixture
def service(notifier):
    """A fresh service for every test: asha 2000, ben 500, club 0, platform 0."""
    return demo_service(notifier)
