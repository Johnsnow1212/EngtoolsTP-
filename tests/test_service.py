import pytest
import requests
from campuspay.service import PaymentService
from campuspay.exceptions import (
    InsufficientFundsError,
    MissingApiKeyError,
    NotificationFailedError,
)


def test_notification_missing_api_key_raises(monkeypatch, empty_repo):
    monkeypatch.delenv("CAMPUSPAY_API_KEY", raising=False)
    service = PaymentService(empty_repo)
    with pytest.raises(MissingApiKeyError):
        service.send_payment_notification("alice", 800, "Coffee")


def test_notification_success_mocked(monkeypatch, empty_repo):
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_secret_123")
    called = []

    class DummyResponse:
        status_code = 200

    def fake_post(url, json=None, headers=None, timeout=None):
        called.append((url, json, headers, timeout))
        return DummyResponse()

    monkeypatch.setattr(requests, "post", fake_post)
    service = PaymentService(empty_repo)

    result = service.send_payment_notification("alice", 800, "Lunch")
    assert result is True
    assert len(called) == 1
    assert called[0][1] == {"student_id": "alice", "amount_cents": 800, "message": "Lunch"}


def test_notification_network_failure_handled(monkeypatch, empty_repo):
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_secret_123")

    def fake_post_error(*args, **kwargs):
        raise requests.exceptions.ConnectionError("Network down")

    monkeypatch.setattr(requests, "post", fake_post_error)
    service = PaymentService(empty_repo)

    with pytest.raises(NotificationFailedError, match="Failed to reach notification gateway"):
        service.send_payment_notification("alice", 800, "Lunch")


def test_pay_with_discount_success(monkeypatch, funded_repo):
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_secret_123")

    class DummyResponse:
        status_code = 200

    monkeypatch.setattr(requests, "post", lambda *args, **kwargs: DummyResponse())
    service = PaymentService(funded_repo)

    charged = service.pay_with_discount("alice", 1000, "Campus Cafeteria")
    assert charged == 800
    assert funded_repo.get_wallet("alice").balance_cents == 4200


def test_notification_http_error_status_raises(monkeypatch, empty_repo):
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_secret_123")

    class ErrorResponse:
        status_code = 500

    monkeypatch.setattr(requests, "post", lambda *args, **kwargs: ErrorResponse())
    service = PaymentService(empty_repo)

    with pytest.raises(NotificationFailedError, match="HTTP error: 500"):
        service.send_payment_notification("alice", 500, "Book")


def test_pay_with_discount_insufficient_funds_raises(monkeypatch, funded_repo):
    monkeypatch.setenv("CAMPUSPAY_API_KEY", "test_secret_123")
    service = PaymentService(funded_repo)

    with pytest.raises(InsufficientFundsError):
        service.pay_with_discount("bob", 5000, "Expensive Textbook")
