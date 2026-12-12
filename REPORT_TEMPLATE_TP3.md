# TP 3 — Student Team Report: TDD Relay & CampusPay

**Course:** Engineering Tools — Session 3 (CM3)  
**Institution:** EPITA — School of Engineering and Computer Science  
**Instructor:** Ismail Lachheb  

---

## 👥 Team Information

| Role | Student Full Name | EPITA Login | GitHub Username | Assigned Lead Responsibility |
| :--- | :--- | :--- | :--- | :--- |
| **Student A** | Saad Ejadiani | `saad.ejadiani@epita.fr` | `@SaadEjadiani125` | Cycle 1 Tests (RED) & Cycle 3 Logic (GREEN) |
| **Student B** | Kiran Kumar Ganesan | `kiran-kumar.ganesan@epita.fr` | `@Johnsnow1212` | Cycle 2 Tests (RED) & Cycle 1 Logic (GREEN) |
| **Student C** | Mithran Jaganmohan | `mithran.jaganmohan@epita.fr` | `@mithranmrc1` | Cycle 3 Tests (RED) & Cycle 2 Logic (GREEN) |

- **Team / Group ID:** `DSA GROUP 2`
- **Team GitHub Repository:** `https://github.com/Johnsnow1212/EngtoolsTP-`

---

## Part 1: Scaffolding, PyTest Setup & Fixture Architecture

### 1. PyTest Fixture Lifecycle (`yield` vs `return`)
*Explain why your `empty_repo` fixture in `conftest.py` uses `yield` instead of a plain `return`. Describe what happens before the `yield`, during test execution, and after the `yield`:*

> **Answer:**
> Using `yield` instead of `return` turns the fixture into a context-managed setup-and-teardown generator:
> - **Before `yield` (Setup):** Pytest instantiates a fresh, clean `WalletRepository()` instance (`repo = WalletRepository()`).
> - **During test execution:** Pytest suspends the fixture function and injects the yielded `repo` object into the test function (and any dependent fixtures like `funded_repo`) so the test can add wallets, run transfers, and perform assertions.
> - **After `yield` (Teardown):** Once the test finishes—even if an assertion fails or an exception is raised—Pytest resumes execution right after the `yield` statement and runs `repo.clear()`, guaranteeing that all in-memory state is wiped clean before the next test starts.

### 2. State Isolation & Flaky Tests
*Why is state isolation between tests critical? What would happen if `empty_repo` were scoped as `scope="session"` and tests mutated the same dictionary without cleanup?*

> **Answer:**
> State isolation ensures that every test is deterministic, repeatable, and independent of the order in which tests run. If `empty_repo` were configured with `scope="session"` without teardown cleanup, all tests across the entire test suite would share and mutate the exact same `_wallets` dictionary in memory. Wallets created or modified in earlier tests (such as `"alice"`, `"bob"`, or `"charlie"`) would persist into subsequent tests, causing false `DuplicateAccountError` exceptions, inaccurate balance assertions, and order-dependent ("flaky") test failures whenever a subset of tests is run or reordered.

---

## Part 2: TDD Cycle 1 — Models, Validation & Parametrization

**Tests Lead (RED):** Student A  
**Logic Implementer (GREEN):** Student B  

### 1. Inventory of Tests Designed for Cycle 1

| Test Function Name | Targeted Function / Class | Assertion Type / Expected Behavior |
| :--- | :--- | :--- |
| `test_wallet_creation_valid` | `Wallet` | Valid attributes initialization (`student_id`, `balance_cents`, default `"standard"` profile) |
| `test_wallet_creation_negative_balance_raises` | `Wallet` | `NegativeBalanceError` on negative balance (`balance_cents=-100`) |
| `test_calculate_discount_valid` | `calculate_discount` | Parametrized discount calculations across `"boursier"`, `"standard"`, rounding, and `0` boundaries |
| `test_calculate_discount_invalid_profile_raises` | `calculate_discount` | `InvalidProfileError` on unrecognized profile (`"vip"`) |

### 2. Parametrized Discount Matrix
*Paste the code snippet of your `@pytest.mark.parametrize` test:*

```python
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
```

### 3. Git TDD Evidence
- **Commit SHA for Failing Tests (RED):** `f71f9c4` — *Commit message: `test(cycle1): add tests for wallet validation and parametrized discounts`*
- **Commit SHA for Passing Logic (GREEN):** `86db99b` — *Commit message: `feat(cycle1): implement wallet validation and discount logic`*

---

## Part 3: TDD Cycle 2 — In-Memory Store & Atomic Transfers

**Tests Lead (RED):** Student B  
**Logic Implementer (GREEN):** Student C  

### 1. Inventory of Tests Designed for Cycle 2

| Test Function Name | Targeted Requirement | Expected Behavior |
| :--- | :--- | :--- |
| `test_add_and_get_wallet` | Storage & Retrieval | Store and retrieve wallet by `student_id` |
| `test_add_duplicate_wallet_raises` | Deduplication | `DuplicateAccountError` on existing `student_id` |
| `test_transfer_success` | Transfer logic | Funds moved accurately between accounts (`alice` 5000 $\to$ 3500, `bob` 2000 $\to$ 3500) |
| `test_transfer_insufficient_funds_leaves_balances_untouched` | Atomicity guarantee | State unchanged on transfer failure (`bob` remains 2000, `alice` remains 5000) |

### 2. Atomic Transfer Verification
*Paste the code of your test proving that no funds were deducted when a transfer failed:*

```python
def test_transfer_insufficient_funds_leaves_balances_untouched(funded_repo):
    with pytest.raises(InsufficientFundsError):
        funded_repo.transfer("bob", "alice", 9999)
    assert funded_repo.get_wallet("bob").balance_cents == 2000
    assert funded_repo.get_wallet("alice").balance_cents == 5000
```

### 3. Git TDD Evidence
- **Commit SHA for Failing Tests (RED):** `dd7a376` — *Commit message: `test(cycle2): add repo fixtures and atomic transfer tests`*
- **Commit SHA for Passing Logic (GREEN):** `3065764` — *Commit message: `test(cycle2): add repo fixtures and atomic transfer tests` (implemented `WalletRepository` in `src/campuspay/repository.py`)*

---

## Part 4: TDD Cycle 3 — External Isolation & Mocking with `monkeypatch`

**Tests Lead (RED):** Student C  
**Logic Implementer (GREEN):** Student A  

### 1. Inventory of Tests Designed for Cycle 3

| Test Function Name | Mock Target | Simulating Scenario |
| :--- | :--- | :--- |
| `test_notification_missing_api_key_raises` | `monkeypatch.delenv` | Missing `CAMPUSPAY_API_KEY` raises `MissingApiKeyError` |
| `test_notification_success_mocked` | `monkeypatch.setattr` | Fake HTTP 200 response from `requests.post` without network access |
| `test_notification_network_failure_handled` | `monkeypatch.setattr` | `requests.exceptions.ConnectionError` wrapped into `NotificationFailedError` |
| `test_pay_with_discount_success` | Mocked post + funded repo | End-to-end discounted payment (`1000` $\to$ `800` cents) and notification |

### 2. Network Isolation Proof
*Explain how your test proves that no real network packets were transmitted during test runs:*

> **Answer:**
> In Python, functions on imported modules are first-class attributes stored in the module's `__dict__` namespace. Calling `monkeypatch.setattr(requests, "post", fake_post)` dynamically replaces the `post` attribute reference on the `requests` module object in memory with our local Python stub (`fake_post` or `fake_post_error`) for the duration of the test, and automatically restores the original `requests.post` function during test teardown. Because `PaymentService.send_payment_notification` looks up `requests.post` at call time, it invokes our in-memory function directly—never opening a TCP socket, performing DNS resolution on `api.campuspay-notifications.internal`, or sending packets over the network. Furthermore, recording the invocation arguments into a local `called` list proves our stub intercepted the exact payload (`student_id`, `amount_cents`, `message`) locally.

### 3. Git TDD Evidence
- **Commit SHA for Failing Tests (RED):** `51b84e7` — *Commit message: `test(cycle3): add mocked notification and payment integration tests`*
- **Commit SHA for Passing Logic (GREEN):** `0b83e99` — *Commit message: `feat(cycle3): implement resilient PaymentService`*

---

## Part 5: Quality Gate & Coverage Report

Paste the terminal output of:
```bash
uv run pytest --cov=src --cov-branch --cov-report=term-missing
```

```text
============================= test session starts ==============================
platform darwin -- Python 3.14.8, pytest-9.2.0, pluggy-1.7.0 -- /Users/saadejadiani/EngToolsTP3/EngtoolsTP-/.venv/bin/python
cachedir: .pytest_cache
rootdir: /Users/saadejadiani/EngToolsTP3/EngtoolsTP-
configfile: pyproject.toml
testpaths: tests
plugins: cov-7.1.0
collected 22 items                                                             

tests/test_repository.py::test_add_and_get_wallet PASSED                 [  4%]
tests/test_repository.py::test_add_duplicate_wallet_raises PASSED        [  9%]
tests/test_repository.py::test_transfer_success PASSED                   [ 13%]
tests/test_repository.py::test_transfer_insufficient_funds_leaves_balances_untouched PASSED [ 18%]
tests/test_repository.py::test_transfer_unknown_account_raises PASSED    [ 22%]
tests/test_repository.py::test_repository_count_and_invalid_transfers PASSED [ 27%]
tests/test_service.py::test_notification_missing_api_key_raises PASSED   [ 31%]
tests/test_service.py::test_notification_success_mocked PASSED           [ 36%]
tests/test_service.py::test_notification_network_failure_handled PASSED  [ 40%]
tests/test_service.py::test_pay_with_discount_success PASSED             [ 45%]
tests/test_service.py::test_notification_http_error_status_raises PASSED [ 50%]
tests/test_service.py::test_pay_with_discount_insufficient_funds_raises PASSED [ 54%]
tests/test_wallet.py::test_wallet_creation_valid PASSED                  [ 59%]
tests/test_wallet.py::test_wallet_creation_negative_balance_raises PASSED [ 63%]
tests/test_wallet.py::test_calculate_discount_valid[1000-boursier-200] PASSED [ 68%]
tests/test_wallet.py::test_calculate_discount_valid[1555-boursier-311] PASSED [ 72%]
tests/test_wallet.py::test_calculate_discount_valid[1000-standard-0] PASSED [ 77%]
tests/test_wallet.py::test_calculate_discount_valid[0-boursier-0] PASSED [ 81%]
tests/test_wallet.py::test_calculate_discount_valid[0-standard-0] PASSED [ 86%]
tests/test_wallet.py::test_calculate_discount_invalid_profile_raises PASSED [ 90%]
tests/test_wallet.py::test_wallet_invalid_profile_raises PASSED          [ 95%]
tests/test_wallet.py::test_calculate_discount_negative_amount_raises PASSED [100%]

================================ tests coverage ================================
_______________ coverage: platform darwin, python 3.14.8-final-0 _______________

Name                          Stmts   Miss Branch BrPart  Cover   Missing
-------------------------------------------------------------------------
src/campuspay/__init__.py         5      0      0      0   100%
src/campuspay/exceptions.py      16      0      0      0   100%
src/campuspay/repository.py      29      0     10      0   100%
src/campuspay/service.py         30      0      6      0   100%
src/campuspay/wallet.py          19      0     10      0   100%
-------------------------------------------------------------------------
TOTAL                            99      0     26      0   100%
Required test coverage of 85.0% reached. Total coverage: 100.00%
============================== 22 passed in 0.04s ==============================
```

- **Final Branch Coverage Percentage:** `100.00 %`
