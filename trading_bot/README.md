# Binance Futures Testnet Trading Bot

A clean, production-ready Python CLI for placing orders on the **Binance USDT-M Futures Testnet**.

Supports **MARKET**, **LIMIT**, and **STOP_MARKET** orders with structured logging, full input validation, and robust error handling.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Public package API
│   ├── client.py            # Binance REST client (signing, requests, error handling)
│   ├── orders.py            # Order placement logic + OrderResult wrapper
│   ├── validators.py        # Input validation (raises ValueError with clear messages)
│   └── logging_config.py   # File + console logging setup
├── cli.py                   # CLI entry point (argparse + interactive mode)
├── logs/                    # Auto-created; contains dated .log files + samples
│   ├── market_order_sample.log
│   └── limit_order_sample.log
├── README.md
└── requirements.txt
```

---

## Setup

### 1. Prerequisites

- Python 3.8+
- A [Binance Futures Testnet](https://testnet.binancefuture.com) account with API credentials

### 2. Install dependencies

```bash
cd trading_bot
pip install -r requirements.txt
```

### 3. Set credentials

The bot reads credentials from environment variables (recommended) or prompts interactively.

**Linux / macOS:**
```bash
export BINANCE_TESTNET_API_KEY="your_api_key_here"
export BINANCE_TESTNET_API_SECRET="your_api_secret_here"
```

**Windows (PowerShell):**
```powershell
$env:BINANCE_TESTNET_API_KEY = "your_api_key_here"
$env:BINANCE_TESTNET_API_SECRET = "your_api_secret_here"
```

---

## How to Run

### MARKET order — buy 0.01 BTC

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

**Output:**
```
══════════════════════════════════════════════════
  ORDER REQUEST SUMMARY
══════════════════════════════════════════════════
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.01
══════════════════════════════════════════════════

──────────────────────────────────────────────────
  ORDER RESULT
──────────────────────────────────────────────────
  Order ID      : 4610280659
  Client OID    : web_sXRrqFkZhRnQGLuXbgPO
  Symbol        : BTCUSDT
  Side          : BUY
  Type          : MARKET
  Status        : FILLED
  Orig Qty      : 0.01
  Executed Qty  : 0.01
  Avg Price     : 57423.10
──────────────────────────────────────────────────
  ✔ Order placed successfully!
```

---

### LIMIT order — sell 0.01 BTC at $60,000

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000
```

---

### STOP_MARKET order — stop-loss at $55,000 (bonus type)

```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 --stop-price 55000
```

Add `--reduce-only` to ensure the order only closes an existing position:

```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 --stop-price 55000 --reduce-only
```

---

### Interactive / prompted mode

```bash
python cli.py --interactive
```

Prompts for each field with validation and retry on bad input:

```
  ╔══════════════════════════════════════╗
  ║   Binance Futures Testnet – Orders   ║
  ╚══════════════════════════════════════╝

  Symbol (e.g. BTCUSDT): ETHUSDT
  Side [BUY/SELL]: BUY
  Order type [MARKET/LIMIT/STOP_MARKET]: LIMIT
  Quantity: 0.5
  Limit Price: 2800
  Reduce only? [y/N]: n
```

---

### Debug logging

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01 --log-level DEBUG
```

Logs are written to `logs/trading_bot_YYYYMMDD.log`. Pass `--log-dir /path/to/logs` to change location.

---

## All CLI Flags

| Flag | Default | Description |
|------|---------|-------------|
| `--symbol` | required | Trading pair, e.g. `BTCUSDT` |
| `--side` | required | `BUY` or `SELL` |
| `--type` | required | `MARKET`, `LIMIT`, or `STOP_MARKET` |
| `--quantity` | required | Order size, e.g. `0.01` |
| `--price` | — | Limit price (LIMIT orders only) |
| `--stop-price` | — | Trigger price (STOP_MARKET orders only) |
| `--reduce-only` | false | Only reduce an existing position |
| `--interactive` | false | Launch interactive prompt mode |
| `--log-level` | `INFO` | `DEBUG` / `INFO` / `WARNING` / `ERROR` |
| `--log-dir` | `logs/` | Directory for log files |

---

## Error Handling

| Scenario | Behaviour |
|----------|-----------|
| Missing required flag | argparse prints usage and exits with code 1 |
| Invalid side / order type | Validation error printed; exits before any API call |
| Missing price for LIMIT | Validation error printed; exits before any API call |
| Binance API error (e.g. -2019) | Error code and message printed; logged as ERROR |
| Network failure | Clear message printed; logged as ERROR |
| Timeout | Clear message printed; logged as ERROR |

---

## Assumptions

- **Testnet only.** The base URL is hard-coded to `https://testnet.binancefuture.com`. Switching to production requires changing `_BASE_URL` in `bot/client.py`.
- **USDT-M Futures.** The `/fapi/v1/order` endpoint is used exclusively.
- **No python-binance dependency.** All HTTP communication uses the standard `requests` library for maximum transparency and minimal dependencies.
- **Decimal precision.** Quantities and prices are handled as Python `Decimal` during validation to avoid float rounding issues, then converted to strings for the API.
- **Testnet leverage/filters.** The testnet may enforce different symbol precision or quantity filters than production. If you get a `-1111` or `-1013` error, adjust quantity/price to match the testnet symbol's step sizes (visible in `/fapi/v1/exchangeInfo`).

---

## Running Tests (optional)

```bash
python -m pytest tests/ -v   # if tests/ directory is added
```

---

## License

MIT
