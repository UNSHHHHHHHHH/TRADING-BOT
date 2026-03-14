"""Binance Futures Testnet trading bot package."""

from .client import BinanceFuturesClient, BinanceAPIError
from .orders import place_market_order, place_limit_order, place_stop_market_order, OrderResult
from .logging_config import setup_logging
from .validators import validate_order_params

__all__ = [
    "BinanceFuturesClient",
    "BinanceAPIError",
    "place_market_order",
    "place_limit_order",
    "place_stop_market_order",
    "OrderResult",
    "setup_logging",
    "validate_order_params",
]
