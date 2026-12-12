import pytest
from campuspay.wallet import Wallet, calculate_discount
from campuspay.exceptions import NegativeBalanceError, InvalidProfileError


def test_wallet_creation_valid():
    wallet = Wallet(student_id="alice.smith", balance_cents=5000)
    assert wallet.student_id == "alice.smith"
    assert wallet.balance_cents == 5000
    assert wallet.profile == "standard"


def test_wallet_creation_negative_balance_raises():
    with pytest.raises(NegativeBalanceError):
        Wallet(student_id="alice.smith", balance_cents=-100)


@pytest.mark.parametrize(
    "amount_cents, profile, expected_discount",
    [
        (1000, "boursier", 200),
        (1555, "boursier", 311),
        (1000, "standard", 0),
        (0, "boursier", 0),
        (0, "standard", 0),
    ],
)
def test_calculate_discount_valid(amount_cents, profile, expected_discount):
    assert calculate_discount(amount_cents, profile) == expected_discount


def test_calculate_discount_invalid_profile_raises():
    with pytest.raises(InvalidProfileError):
        calculate_discount(1000, "vip")


def test_wallet_invalid_profile_raises():
    with pytest.raises(InvalidProfileError):
        Wallet(student_id="dave", balance_cents=100, profile="invalid")


def test_calculate_discount_negative_amount_raises():
    with pytest.raises(ValueError):
        calculate_discount(-50, "standard")
