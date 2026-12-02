"""Vending machine implementation (Phase 3: Lean 4 verified specification)."""

from __future__ import annotations

VALID_COINS: frozenset[int] = frozenset({10, 50, 100, 500})


class InvalidCoinError(ValueError):
    """Raised when an unsupported coin denomination is inserted."""


class InvalidPriceError(ValueError):
    """Raised when a non-positive item price is requested."""


class OutOfStockError(ValueError):
    """Raised when attempting to buy with zero stock remaining."""


class InsufficientBalanceError(ValueError):
    """Raised when the inserted balance is less than the item price."""


class InsufficientChangeError(ValueError):
    """Raised when the machine lacks enough change in its change pool."""


class VendingMachine:
    """A simple vending machine tracking stock, balance, sales, and change pool."""

    def __init__(self, stock: int = 10, change_pool: int = 1000) -> None:
        self.stock: int = stock
        self.change_pool: int = change_pool
        self.balance: int = 0
        self.sales: int = 0
        self.dispensed_change: int = 0
        self.total_inserted: int = 0

    def insert(self, amount: int) -> int:
        """Insert a valid coin and return the updated balance."""
        if amount not in VALID_COINS:
            raise InvalidCoinError(f"Unsupported coin: {amount}")
        self.balance += amount
        self.total_inserted += amount
        return self.balance

    def buy(self, item_price: int) -> int:
        """Purchase an item of `item_price` yen and return the change."""
        if item_price <= 0:
            raise InvalidPriceError(f"Item price must be positive: {item_price}")
        if self.stock <= 0:
            raise OutOfStockError("Item is out of stock")
        if self.balance < item_price:
            raise InsufficientBalanceError(
                f"Insufficient balance: balance={self.balance}, price={item_price}"
            )

        change = self.balance - item_price
        if self.change_pool < change:
            raise InsufficientChangeError(
                f"Insufficient change pool: pool={self.change_pool}, required={change}"
            )
        self.stock -= 1
        self.sales += item_price
        self.dispensed_change += change
        self.change_pool -= change
        self.balance = 0
        return change

    def refund(self) -> int:
        """Refund the current balance in full and return the refunded amount."""
        refunded = self.balance
        self.dispensed_change += refunded
        self.balance = 0
        return refunded
