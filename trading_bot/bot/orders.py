"""
Order placement logic — sits between the CLI and the raw Binance client.
Formats requests, calls the client, and returns structured result dicts.
"""

from __future__ import annotations

import logging
from decimal import Decimal
from typing import Any, Dict, Optional

from .client import BinanceFuturesClient, BinanceAPIError
from .validators import validate_order_params

logger = logging.getLogger("trading_bot.orders")


class OrderResult:
    """Lightweight wrapper around a Binance order response."""

    def __init__(self, raw: Dict[str, Any]) -> None:
        self.raw = raw
        self.order_id: int = raw.get("orderId", 0)
        self.client_order_id: str = raw.get("clientOrderId", "")
        self.symbol: str = raw.get("symbol", "")
        self.side: str = raw.get("side", "")
        self.order_type: str = raw.get("type", "")
        self.orig_qty: str = raw.get("origQty", "0")
        self.executed_qty: str = raw.get("executedQty", "0")
        self.avg_price: str = raw.get("avgPrice", "0")
        self.price: str = raw.get("price", "0")
        self.stop_price: str = raw.get("stopPrice", "0")
        self.status: str = raw.get("status", "UNKNOWN")
        self.time_in_force: str = raw.get("timeInForce", "")
        self.update_time: int = raw.get("updateTime", 0)

    def summary(self) -> str:
        """Return a human-readable multi-line summary."""
        lines = [
            "─" * 50,
            "  ORDER RESULT",
            "─" * 50,
            f"  Order ID      : {self.order_id}",
            f"  Client OID    : {self.client_order_id}",
            f"  Symbol        : {self.symbol}",
            f"  Side          : {self.side}",
            f"  Type          : {self.order_type}",
            f"  Status        : {self.status}",
            f"  Orig Qty      : {self.orig_qty}",
            f"  Executed Qty  : {self.executed_qty}",
            f"  Avg Price     : {self.avg_price}",
        ]
        if self.order_type == "LIMIT":
            lines.append(f"  Limit Price   : {self.price}")
            lines.append(f"  Time In Force : {self.time_in_force}")
        if self.order_type == "STOP_MARKET":
            lines.append(f"  Stop Price    : {self.stop_price}")
        lines.append("─" * 50)
        return "\n".join(lines)


def place_market_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: str | float,
    reduce_only: bool = False,
) -> OrderResult:
    """
    Place a MARKET order.

    Args:
        client:      Authenticated BinanceFuturesClient.
        symbol:      E.g. "BTCUSDT".
        side:        "BUY" or "SELL".
        quantity:    Order size.
        reduce_only: Only reduce an existing position.

    Returns:
        OrderResult wrapping the Binance response.
    """
    params = validate_order_params(symbol, side, "MARKET", quantity)
    logger.info(
        "Placing MARKET order: symbol=%s side=%s qty=%s",
        params["symbol"],
        params["side"],
        params["quantity"],
    )
    raw = client.place_order(
        symbol=params["symbol"],
        side=params["side"],
        order_type="MARKET",
        quantity=str(params["quantity"]),
        reduce_only=reduce_only,
    )
    result = OrderResult(raw)
    logger.info("MARKET order placed successfully. orderId=%s status=%s", result.order_id, result.status)
    return result


def place_limit_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: str | float,
    price: str | float,
    time_in_force: str = "GTC",
    reduce_only: bool = False,
) -> OrderResult:
    """
    Place a LIMIT order.

    Args:
        client:         Authenticated BinanceFuturesClient.
        symbol:         E.g. "BTCUSDT".
        side:           "BUY" or "SELL".
        quantity:       Order size.
        price:          Limit price.
        time_in_force:  GTC (default), IOC, or FOK.
        reduce_only:    Only reduce an existing position.

    Returns:
        OrderResult wrapping the Binance response.
    """
    params = validate_order_params(symbol, side, "LIMIT", quantity, price=price)
    logger.info(
        "Placing LIMIT order: symbol=%s side=%s qty=%s price=%s tif=%s",
        params["symbol"],
        params["side"],
        params["quantity"],
        params["price"],
        time_in_force,
    )
    raw = client.place_order(
        symbol=params["symbol"],
        side=params["side"],
        order_type="LIMIT",
        quantity=str(params["quantity"]),
        price=str(params["price"]),
        time_in_force=time_in_force,
        reduce_only=reduce_only,
    )
    result = OrderResult(raw)
    logger.info("LIMIT order placed successfully. orderId=%s status=%s", result.order_id, result.status)
    return result


def place_stop_market_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: str | float,
    stop_price: str | float,
    reduce_only: bool = False,
) -> OrderResult:
    """
    Place a STOP_MARKET order (bonus order type).

    When the market price hits stop_price the order executes at market.
    Commonly used as a stop-loss.

    Args:
        client:      Authenticated BinanceFuturesClient.
        symbol:      E.g. "BTCUSDT".
        side:        "BUY" or "SELL".
        quantity:    Order size.
        stop_price:  Trigger price.
        reduce_only: Only reduce an existing position.

    Returns:
        OrderResult wrapping the Binance response.
    """
    params = validate_order_params(symbol, side, "STOP_MARKET", quantity, stop_price=stop_price)
    logger.info(
        "Placing STOP_MARKET order: symbol=%s side=%s qty=%s stop_price=%s",
        params["symbol"],
        params["side"],
        params["quantity"],
        params["stop_price"],
    )
    raw = client.place_order(
        symbol=params["symbol"],
        side=params["side"],
        order_type="STOP_MARKET",
        quantity=str(params["quantity"]),
        stop_price=str(params["stop_price"]),
        reduce_only=reduce_only,
    )
    result = OrderResult(raw)
    logger.info(
        "STOP_MARKET order placed successfully. orderId=%s status=%s",
        result.order_id,
        result.status,
    )
    return result
