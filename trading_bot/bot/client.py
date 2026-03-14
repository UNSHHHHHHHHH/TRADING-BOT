"""
Low-level Binance Spot Testnet REST client.
Handles request signing, error parsing, and raw HTTP communication.
"""

from __future__ import annotations

import hashlib
import hmac
import logging
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

logger = logging.getLogger("trading_bot.client")

_BASE_URL = "https://testnet.binance.vision"
_DEFAULT_TIMEOUT = 10  # seconds


class BinanceAPIError(Exception):
    """Raised when the Binance API returns an error payload."""

    def __init__(self, code: int, msg: str) -> None:
        self.code = code
        self.msg = msg
        super().__init__(f"Binance API error {code}: {msg}")


class BinanceFuturesClient:
    """
    Minimal authenticated client for Binance Spot Testnet.

    Attributes:
        api_key:    Testnet API key.
        api_secret: Testnet API secret.
        base_url:   Base URL (default spot testnet).
        timeout:    HTTP request timeout in seconds.
    """

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = _BASE_URL,
        timeout: int = _DEFAULT_TIMEOUT,
    ) -> None:
        if not api_key or not api_secret:
            raise ValueError("api_key and api_secret must not be empty.")
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._session = requests.Session()
        self._session.headers.update(
            {
                "X-MBX-APIKEY": self.api_key,
                "Content-Type": "application/x-www-form-urlencoded",
            }
        )
        logger.debug("BinanceFuturesClient initialised (base_url=%s)", self.base_url)

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _sign(self, params: Dict[str, Any]) -> str:
        """Return HMAC-SHA256 signature for the given params dict."""
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    def _timestamp(self) -> int:
        return int(time.time() * 1000)

    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        """Parse response; raise BinanceAPIError on non-2xx or error body."""
        logger.debug(
            "Response status=%s url=%s body=%s",
            response.status_code,
            response.url,
            response.text[:500],
        )
        try:
            data = response.json()
        except ValueError:
            response.raise_for_status()
            return {}

        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            raise BinanceAPIError(data["code"], data.get("msg", "Unknown error"))

        if not response.ok:
            raise BinanceAPIError(response.status_code, response.text[:200])

        return data

    # ------------------------------------------------------------------
    # Public API methods
    # ------------------------------------------------------------------

    def get_server_time(self) -> int:
        """Return Binance server time in milliseconds."""
        url = f"{self.base_url}/api/v3/time"
        logger.debug("GET %s", url)
        resp = self._session.get(url, timeout=self.timeout)
        data = self._handle_response(resp)
        return data["serverTime"]

    def get_exchange_info(self) -> Dict[str, Any]:
        """Return full exchange info (symbol specs, filters, etc.)."""
        url = f"{self.base_url}/api/v3/exchangeInfo"
        logger.debug("GET %s", url)
        resp = self._session.get(url, timeout=self.timeout)
        return self._handle_response(resp)

    def get_account(self) -> Dict[str, Any]:
        """Return account info including balances."""
        url = f"{self.base_url}/api/v3/account"
        params: Dict[str, Any] = {"timestamp": self._timestamp()}
        params["signature"] = self._sign(params)
        logger.debug("GET %s params=%s", url, {k: v for k, v in params.items() if k != "signature"})
        resp = self._session.get(url, params=params, timeout=self.timeout)
        return self._handle_response(resp)

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: Optional[str] = None,
        stop_price: Optional[str] = None,
        time_in_force: str = "GTC",
        reduce_only: bool = False,
    ) -> Dict[str, Any]:
        """
        Place a spot order.

        Args:
            symbol:        Trading pair (e.g. BTCUSDT).
            side:          BUY or SELL.
            order_type:    MARKET, LIMIT, or STOP_LOSS_LIMIT.
            quantity:      Order quantity as string.
            price:         Limit price (LIMIT orders only).
            stop_price:    Trigger price (STOP_LOSS_LIMIT orders only).
            time_in_force: GTC, IOC, or FOK (LIMIT orders only).
            reduce_only:   Ignored for spot orders (futures-only concept).

        Returns:
            Raw order response dict from Binance.
        """
        url = f"{self.base_url}/api/v3/order"
        params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
            "timestamp": self._timestamp(),
        }
        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = time_in_force
        if order_type in ("STOP_LOSS_LIMIT", "TAKE_PROFIT_LIMIT"):
            params["stopPrice"] = stop_price
            params["price"] = price
            params["timeInForce"] = time_in_force

        params["signature"] = self._sign(params)

        log_params = {k: v for k, v in params.items() if k != "signature"}
        logger.info("POST %s | params=%s", url, log_params)

        try:
            resp = self._session.post(url, data=params, timeout=self.timeout)
        except requests.exceptions.ConnectionError as exc:
            logger.error("Network error placing order: %s", exc)
            raise ConnectionError(f"Could not connect to Binance: {exc}") from exc
        except requests.exceptions.Timeout as exc:
            logger.error("Timeout placing order: %s", exc)
            raise TimeoutError("Request to Binance timed out.") from exc

        data = self._handle_response(resp)
        logger.info("Order response: %s", data)
        return data

    def get_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """Query a specific order by orderId."""
        url = f"{self.base_url}/api/v3/order"
        params: Dict[str, Any] = {
            "symbol": symbol,
            "orderId": order_id,
            "timestamp": self._timestamp(),
        }
        params["signature"] = self._sign(params)
        resp = self._session.get(url, params=params, timeout=self.timeout)
        return self._handle_response(resp)

    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """Cancel an open order."""
        url = f"{self.base_url}/api/v3/order"
        params: Dict[str, Any] = {
            "symbol": symbol,
            "orderId": order_id,
            "timestamp": self._timestamp(),
        }
        params["signature"] = self._sign(params)
        resp = self._session.delete(url, params=params, timeout=self.timeout)
        return self._handle_response(resp)

    def close(self) -> None:
        """Close the underlying HTTP session."""
        self._session.close()
        logger.debug("HTTP session closed.")

    def __enter__(self) -> "BinanceFuturesClient":
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()
