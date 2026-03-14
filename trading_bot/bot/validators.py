"""
Input validation helpers for order parameters.
Raises ValueError with human-readable messages on invalid input.
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import Optional

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}


def validate_symbol(symbol: str) -> str:
    """Return upper-cased symbol or raise ValueError."""
    s = symbol.strip().upper()
    if not s or not s.isalnum():
        raise ValueError(
            f"Invalid symbol '{symbol}'. Must be alphanumeric (e.g. BTCUSDT)."
        )
    return s


def validate_side(side: str) -> str:
    """Return upper-cased side or raise ValueError."""
    s = side.strip().upper()
    if s not in VALID_SIDES:
        raise ValueError(
            f"Invalid side '{side}'. Must be one of: {', '.join(sorted(VALID_SIDES))}."
        )
    return s


def validate_order_type(order_type: str) -> str:
    """Return upper-cased order type or raise ValueError."""
    t = order_type.strip().upper()
    if t not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type '{order_type}'. "
            f"Must be one of: {', '.join(sorted(VALID_ORDER_TYPES))}."
        )
    return t


def validate_quantity(quantity: str | float) -> Decimal:
    """Parse and validate quantity; must be positive."""
    try:
        qty = Decimal(str(quantity))
    except InvalidOperation:
        raise ValueError(f"Invalid quantity '{quantity}'. Must be a positive number.")
    if qty <= 0:
        raise ValueError(f"Quantity must be > 0, got {quantity}.")
    return qty


def validate_price(price: Optional[str | float]) -> Optional[Decimal]:
    """
    Parse and validate price.
    Returns None if price is None/empty (acceptable for MARKET orders).
    Raises ValueError if price is provided but invalid.
    """
    if price is None or str(price).strip() == "":
        return None
    try:
        p = Decimal(str(price))
    except InvalidOperation:
        raise ValueError(f"Invalid price '{price}'. Must be a positive number.")
    if p <= 0:
        raise ValueError(f"Price must be > 0, got {price}.")
    return p


def validate_stop_price(stop_price: Optional[str | float]) -> Optional[Decimal]:
    """Validate stop_price; same rules as price."""
    return validate_price(stop_price)


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str | float,
    price: Optional[str | float] = None,
    stop_price: Optional[str | float] = None,
) -> dict:
    """
    Validate all order parameters together and enforce cross-field rules.

    Returns a dict of validated, normalised values.
    """
    validated = {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validate_order_type(order_type),
        "quantity": validate_quantity(quantity),
        "price": validate_price(price),
        "stop_price": validate_stop_price(stop_price),
    }

    if validated["order_type"] == "LIMIT" and validated["price"] is None:
        raise ValueError("Price is required for LIMIT orders.")

    if validated["order_type"] == "STOP_MARKET" and validated["stop_price"] is None:
        raise ValueError("stop_price is required for STOP_MARKET orders.")

    if validated["order_type"] == "MARKET" and validated["price"] is not None:
        raise ValueError("Price should not be provided for MARKET orders.")

    return validated
