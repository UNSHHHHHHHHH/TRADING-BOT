#!/usr/bin/env python3
"""
CLI entry point for the Binance Futures Testnet trading bot.

Usage examples
--------------
Place a BTC market buy (0.01 BTC):
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

Place a BTC limit sell at $60,000:
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000

Place a stop-market sell (reduce-only):
    python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 \
        --stop-price 55000 --reduce-only

Interactive mode (prompts for all fields):
    python cli.py --interactive
"""

from __future__ import annotations

import argparse
import os
import sys
import textwrap
from typing import Optional

# Ensure package is importable when running cli.py directly
sys.path.insert(0, os.path.dirname(__file__))

from bot import (
    BinanceFuturesClient,
    BinanceAPIError,
    place_market_order,
    place_limit_order,
    place_stop_market_order,
    setup_logging,
)
from bot.validators import validate_order_params, VALID_SIDES, VALID_ORDER_TYPES

# ──────────────────────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────────────────────

def _print_request_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str],
    stop_price: Optional[str],
) -> None:
    print("\n" + "═" * 50)
    print("  ORDER REQUEST SUMMARY")
    print("═" * 50)
    print(f"  Symbol     : {symbol}")
    print(f"  Side       : {side}")
    print(f"  Type       : {order_type}")
    print(f"  Quantity   : {quantity}")
    if price:
        print(f"  Price      : {price}")
    if stop_price:
        print(f"  Stop Price : {stop_price}")
    print("═" * 50 + "\n")


def _get_client() -> BinanceFuturesClient:
    """Build client from env vars or prompt the user."""
    api_key = os.environ.get("BINANCE_TESTNET_API_KEY", "").strip()
    api_secret = os.environ.get("BINANCE_TESTNET_API_SECRET", "").strip()

    if not api_key:
        api_key = input("Enter your Binance Testnet API Key: ").strip()
    if not api_secret:
        api_secret = input("Enter your Binance Testnet API Secret: ").strip()

    if not api_key or not api_secret:
        print("ERROR: API key and secret are required.")
        sys.exit(1)

    return BinanceFuturesClient(api_key=api_key, api_secret=api_secret)


# ──────────────────────────────────────────────────────────────────────────────
# Interactive mode
# ──────────────────────────────────────────────────────────────────────────────

def interactive_mode(client: BinanceFuturesClient) -> None:
    """Prompt the user for all order fields with validation and retry."""
    print("\n  ╔══════════════════════════════════════╗")
    print("  ║   Binance Futures Testnet – Orders   ║")
    print("  ╚══════════════════════════════════════╝\n")

    def ask(prompt: str, choices: Optional[list] = None) -> str:
        while True:
            hint = f" [{'/'.join(choices)}]" if choices else ""
            val = input(f"  {prompt}{hint}: ").strip()
            if not val:
                print("  ✗ Value cannot be empty. Try again.")
                continue
            if choices and val.upper() not in [c.upper() for c in choices]:
                print(f"  ✗ Must be one of: {', '.join(choices)}. Try again.")
                continue
            return val.upper() if choices else val

    symbol = ask("Symbol (e.g. BTCUSDT)")
    side = ask("Side", list(VALID_SIDES))
    order_type = ask("Order type", list(VALID_ORDER_TYPES))

    while True:
        qty_str = input("  Quantity: ").strip()
        try:
            from bot.validators import validate_quantity
            validate_quantity(qty_str)
            break
        except ValueError as e:
            print(f"  ✗ {e}")

    price_str = None
    stop_price_str = None

    if order_type == "LIMIT":
        while True:
            price_str = input("  Limit Price: ").strip()
            try:
                from bot.validators import validate_price
                validate_price(price_str)
                break
            except ValueError as e:
                print(f"  ✗ {e}")

    if order_type == "STOP_MARKET":
        while True:
            stop_price_str = input("  Stop Price: ").strip()
            try:
                from bot.validators import validate_price
                validate_price(stop_price_str)
                break
            except ValueError as e:
                print(f"  ✗ {e}")

    reduce_only = input("  Reduce only? [y/N]: ").strip().lower() == "y"

    _run_order(client, symbol, side, order_type, qty_str, price_str, stop_price_str, reduce_only)


# ──────────────────────────────────────────────────────────────────────────────
# Core order runner
# ──────────────────────────────────────────────────────────────────────────────

def _run_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str],
    stop_price: Optional[str],
    reduce_only: bool,
) -> None:
    """Validate, summarise, and dispatch the order."""
    # Validate all params up-front for a clean error message before any API call
    try:
        params = validate_order_params(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
    except ValueError as exc:
        print(f"\n  ✗ Validation error: {exc}\n")
        sys.exit(1)

    _print_request_summary(
        symbol=params["symbol"],
        side=params["side"],
        order_type=params["order_type"],
        quantity=str(params["quantity"]),
        price=str(params["price"]) if params["price"] else None,
        stop_price=str(params["stop_price"]) if params["stop_price"] else None,
    )

    try:
        if order_type == "MARKET":
            result = place_market_order(
                client,
                symbol=params["symbol"],
                side=params["side"],
                quantity=str(params["quantity"]),
                reduce_only=reduce_only,
            )
        elif order_type == "LIMIT":
            result = place_limit_order(
                client,
                symbol=params["symbol"],
                side=params["side"],
                quantity=str(params["quantity"]),
                price=str(params["price"]),
                reduce_only=reduce_only,
            )
        elif order_type == "STOP_MARKET":
            result = place_stop_market_order(
                client,
                symbol=params["symbol"],
                side=params["side"],
                quantity=str(params["quantity"]),
                stop_price=str(params["stop_price"]),
                reduce_only=reduce_only,
            )

        print(result.summary())
        print("  ✔ Order placed successfully!\n")

    except BinanceAPIError as exc:
        print(f"\n  ✗ Binance API error ({exc.code}): {exc.msg}\n")
        sys.exit(1)
    except (ConnectionError, TimeoutError) as exc:
        print(f"\n  ✗ Network error: {exc}\n")
        sys.exit(1)


# ──────────────────────────────────────────────────────────────────────────────
# Argument parser
# ──────────────────────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=textwrap.dedent(
            """\
            Binance Futures Testnet – Order Placement CLI
            ─────────────────────────────────────────────
            Place MARKET, LIMIT, or STOP_MARKET orders.
            API credentials are read from environment variables
            BINANCE_TESTNET_API_KEY and BINANCE_TESTNET_API_SECRET,
            or prompted interactively if not set.
            """
        ),
        epilog=textwrap.dedent(
            """\
            Examples:
              python cli.py --symbol BTCUSDT --side BUY  --type MARKET     --quantity 0.01
              python cli.py --symbol BTCUSDT --side SELL --type LIMIT       --quantity 0.01 --price 60000
              python cli.py --symbol ETHUSDT --side SELL --type STOP_MARKET --quantity 0.1  --stop-price 2000
              python cli.py --interactive
            """
        ),
    )

    parser.add_argument(
        "--symbol", type=str,
        help="Trading pair symbol, e.g. BTCUSDT",
    )
    parser.add_argument(
        "--side", type=str, choices=["BUY", "SELL"],
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type", dest="order_type", type=str,
        choices=["MARKET", "LIMIT", "STOP_MARKET"],
        help="Order type",
    )
    parser.add_argument(
        "--quantity", type=str,
        help="Order quantity (e.g. 0.01)",
    )
    parser.add_argument(
        "--price", type=str, default=None,
        help="Limit price (required for LIMIT orders)",
    )
    parser.add_argument(
        "--stop-price", dest="stop_price", type=str, default=None,
        help="Stop trigger price (required for STOP_MARKET orders)",
    )
    parser.add_argument(
        "--reduce-only", dest="reduce_only", action="store_true", default=False,
        help="Only reduce an existing position",
    )
    parser.add_argument(
        "--interactive", "-i", action="store_true",
        help="Launch interactive prompt mode",
    )
    parser.add_argument(
        "--log-level", type=str, default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging verbosity (default: INFO)",
    )
    parser.add_argument(
        "--log-dir", type=str, default="logs",
        help="Directory for log files (default: logs/)",
    )
    return parser


# ──────────────────────────────────────────────────────────────────────────────
# Entry point
# ──────────────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    # Initialise logging first so all subsequent code is captured
    setup_logging(log_dir=args.log_dir, log_level=args.log_level)

    with _get_client() as client:
        if args.interactive:
            interactive_mode(client)
            return

        # Non-interactive: all required flags must be present
        required = ["symbol", "side", "order_type", "quantity"]
        missing = [f"--{r.replace('_', '-')}" for r in required if not getattr(args, r, None)]
        if missing:
            parser.error(f"The following arguments are required: {', '.join(missing)}\nUse --interactive for prompted input.")

        _run_order(
            client=client,
            symbol=args.symbol.upper(),
            side=args.side.upper(),
            order_type=args.order_type.upper(),
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
            reduce_only=args.reduce_only,
        )


if __name__ == "__main__":
    main()
