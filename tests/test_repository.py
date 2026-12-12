import pytest
from campuspay.wallet import Wallet
from campuspay.exceptions import (
    DuplicateAccountError,
    InsufficientFundsError,
    AccountNotFoundError,
)
 
 
def test_add_and_get_wallet(empty_repo):
    wallet = Wallet(student_id="charlie", balance_cents=1500)
    empty_repo.add_wallet(wallet)
    retrieved = empty_repo.get_wallet("charlie")
    assert retrieved == wallet
    assert retrieved.balance_cents == 1500
 
 
def test_add_duplicate_wallet_raises(empty_repo):
    empty_repo.add_wallet(Wallet(student_id="charlie", balance_cents=1500))
    with pytest.raises(DuplicateAccountError):
        empty_repo.add_wallet(Wallet(student_id="charlie", balance_cents=500))
 
 
def test_transfer_success(funded_repo):
    funded_repo.transfer("alice", "bob", 1500)
    assert funded_repo.get_wallet("alice").balance_cents == 3500
    assert funded_repo.get_wallet("bob").balance_cents == 3500
 
 
def test_transfer_insufficient_funds_leaves_balances_untouched(funded_repo):
    with pytest.raises(InsufficientFundsError):
        funded_repo.transfer("bob", "alice", 9999)
    assert funded_repo.get_wallet("bob").balance_cents == 2000
    assert funded_repo.get_wallet("alice").balance_cents == 5000
 
 
def test_transfer_unknown_account_raises(funded_repo):
    with pytest.raises(AccountNotFoundError):
        funded_repo.transfer("unknown", "bob", 100)
    with pytest.raises(AccountNotFoundError):
        funded_repo.transfer("alice", "unknown", 100)


def test_repository_count_and_invalid_transfers(funded_repo):
    assert funded_repo.count() == 2
    with pytest.raises(ValueError):
        funded_repo.transfer("alice", "bob", 0)
    with pytest.raises(ValueError):
        funded_repo.transfer("alice", "alice", 100)
