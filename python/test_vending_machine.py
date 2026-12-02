"""Unit tests for the vending machine (Phase 3: includes Lean-discovered edge cases)."""

import pytest

from python.vending_machine import (
    InsufficientBalanceError,
    InsufficientChangeError,
    InvalidCoinError,
    InvalidPriceError,
    OutOfStockError,
    VendingMachine,
)


def assert_money_conservation(vm: VendingMachine) -> None:
    """Check that balance + sales + dispensed_change == total_inserted."""
    assert vm.balance + vm.sales + vm.dispensed_change == vm.total_inserted


def test_insert_valid_coins() -> None:
    vm = VendingMachine()
    assert vm.insert(10) == 10
    assert vm.insert(50) == 60
    assert vm.insert(100) == 160
    assert vm.insert(500) == 660
    assert vm.total_inserted == 660
    assert_money_conservation(vm)


@pytest.mark.parametrize("bad_coin", [0, -10, 1, 5, 200, 1000])
def test_insert_invalid_coin_raises(bad_coin: int) -> None:
    vm = VendingMachine()
    with pytest.raises(InvalidCoinError):
        vm.insert(bad_coin)
    assert vm.balance == 0
    assert vm.total_inserted == 0
    assert_money_conservation(vm)


def test_buy_exact_amount() -> None:
    vm = VendingMachine(stock=5, change_pool=1000)
    vm.insert(100)
    vm.insert(10)
    vm.insert(10)
    change = vm.buy(120)

    assert change == 0
    assert vm.balance == 0
    assert vm.stock == 4
    assert vm.sales == 120
    assert vm.dispensed_change == 0
    assert vm.change_pool == 1000
    assert_money_conservation(vm)


def test_buy_with_change() -> None:
    vm = VendingMachine(stock=5, change_pool=1000)
    vm.insert(500)
    change = vm.buy(120)

    assert change == 380
    assert vm.balance == 0
    assert vm.stock == 4
    assert vm.sales == 120
    assert vm.dispensed_change == 380
    assert vm.change_pool == 620
    assert_money_conservation(vm)


def test_buy_insufficient_balance_raises() -> None:
    vm = VendingMachine(stock=5, change_pool=1000)
    vm.insert(100)
    with pytest.raises(InsufficientBalanceError):
        vm.buy(120)
    assert vm.balance == 100
    assert vm.stock == 5
    assert vm.sales == 0
    assert_money_conservation(vm)


def test_buy_out_of_stock_raises() -> None:
    vm = VendingMachine(stock=0, change_pool=1000)
    vm.insert(500)
    with pytest.raises(OutOfStockError):
        vm.buy(120)
    assert vm.balance == 500
    assert vm.stock == 0
    assert vm.sales == 0
    assert_money_conservation(vm)


@pytest.mark.parametrize("bad_price", [0, -100])
def test_buy_invalid_price_raises(bad_price: int) -> None:
    vm = VendingMachine(stock=5, change_pool=1000)
    vm.insert(500)
    with pytest.raises(InvalidPriceError):
        vm.buy(bad_price)
    assert vm.balance == 500
    assert vm.stock == 5
    assert_money_conservation(vm)


def test_refund_returns_full_balance() -> None:
    vm = VendingMachine()
    vm.insert(100)
    vm.insert(50)
    refunded = vm.refund()

    assert refunded == 150
    assert vm.balance == 0
    assert vm.dispensed_change == 150
    assert_money_conservation(vm)


def test_refund_with_zero_balance() -> None:
    vm = VendingMachine()
    assert vm.refund() == 0
    assert vm.balance == 0
    assert_money_conservation(vm)


def test_multiple_operations_preserve_money() -> None:
    vm = VendingMachine(stock=3, change_pool=1000)
    vm.insert(500)
    assert vm.buy(150) == 350
    vm.insert(100)
    assert vm.refund() == 100
    vm.insert(100)
    vm.insert(50)
    assert vm.buy(150) == 0

    assert vm.stock == 1
    assert vm.sales == 300
    assert vm.dispensed_change == 450
    assert vm.balance == 0
    assert vm.total_inserted == 750
    assert_money_conservation(vm)


def test_buy_insufficient_change_pool_raises() -> None:
    """Edge case discovered by Lean 4: reject purchase when change_pool < balance - price."""
    vm = VendingMachine(stock=5, change_pool=200)
    vm.insert(500)
    with pytest.raises(InsufficientChangeError):
        vm.buy(120)  # requires 380 yen change, but only 200 yen in pool

    assert vm.balance == 500
    assert vm.stock == 5
    assert vm.sales == 0
    assert vm.change_pool == 200
    assert vm.change_pool >= 0
    assert_money_conservation(vm)

    # User can safely recover their money via refund
    assert vm.refund() == 500
    assert vm.balance == 0
    assert_money_conservation(vm)


def test_buy_exact_change_pool_boundary_succeeds() -> None:
    """Boundary case: change_pool == required change succeeds, leaving change_pool == 0."""
    vm = VendingMachine(stock=5, change_pool=380)
    vm.insert(500)
    assert vm.buy(120) == 380

    assert vm.change_pool == 0
    assert vm.stock == 4
    assert vm.sales == 120
    assert_money_conservation(vm)


def test_buy_exact_amount_succeeds_even_when_change_pool_is_zero() -> None:
    """When no change is needed, purchase succeeds even with zero change pool."""
    vm = VendingMachine(stock=5, change_pool=0)
    vm.insert(100)
    vm.insert(10)
    vm.insert(10)
    assert vm.buy(120) == 0

    assert vm.change_pool == 0
    assert vm.stock == 4
    assert vm.sales == 120
    assert_money_conservation(vm)
