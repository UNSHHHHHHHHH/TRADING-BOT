# 🤖 Binance Spot Testnet Trading Bot

A clean, production-ready Python CLI for placing orders on the **Binance Spot Testnet** (`testnet.binance.vision`).

Supports **MARKET** and **LIMIT** orders with structured logging, full input validation, and robust error handling. No third-party Binance SDK — pure `requests`.

---

## ✨ Features

- ✅ Place **MARKET** and **LIMIT** orders via CLI flags or interactive mode
- ✅ HMAC-SHA256 request signing (secure, no 3rd-party SDK)
- ✅ Full input validation with clear error messages before any API call
- ✅ Structured file + console logging (dated `.log` files)
- ✅ Credentials loaded from environment variables (never hardcoded)
- ✅ Interactive prompted mode with retry on bad input

---

## 📁 Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Public package API
│   ├── client.py            # Binance REST client (signing, requests, error handling)
│   ├── orders.py            # Order placement logic + OrderResult wrapper
│   ├── validators.py        # Input validation (raises ValueError with clear messages)
│   └── logging_config.py   # File + console logging setup
├── cli.py                   # CLI entry point (argparse + interactive mode)
├── logs/                    # Auto-created; contains dated .log files
├── .gitignore
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup

### 1. Prerequisites

- Python 3.8+
- A [Binance Spot Testnet](https://testnet.binance.vision) account (log in with GitHub)

### 2. Install dependencies

```bash
cd trading_bot
pip install -r requirements.txt
```

### 3. Set API credentials

Get your API key from [testnet.binance.vision](https://testnet.binance.vision) after logging in with GitHub.

**Windows (PowerShell):**
```powershell
$env:BINANCE_TESTNET_API_KEY    = "your_api_key_here"
$env:BINANCE_TESTNET_API_SECRET = "your_api_secret_here"
```

**Linux / macOS:**
```bash
export BINANCE_TESTNET_API_KEY="your_api_key_here"
export BINANCE_TESTNET_API_SECRET="your_api_secret_here"
```

---

## 🚀 How to Run

```bash
cd trading_bot
```

### MARKET order — buy 0.001 BTC
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**Output:**
```
══════════════════════════════════════════════════
  ORDER REQUEST SUMMARY
══════════════════════════════════════════════════
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.001
══════════════════════════════════════════════════

──────────────────────────────────────────────────
  ORDER RESULT
──────────────────────────────────────────────────
  Order ID      : 16893647
  Client OID    : UgoqXUpt5miBjHeGetrmAr
  Symbol        : BTCUSDT
  Side          : BUY
  Type          : MARKET
  Status        : FILLED
  Orig Qty      : 0.00100000
  Executed Qty  : 0.00100000
──────────────────────────────────────────────────
  ✔ Order placed successfully!
```

### LIMIT order — sell 0.001 BTC at $100,000
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 100000
```

### Interactive / prompted mode
```bash
python cli.py --interactive
```

### Debug logging
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --log-level DEBUG
```

---

## 🏳️ All CLI Flags

| Flag | Default | Description |
|------|---------|-------------|
| `--symbol` | required | Trading pair, e.g. `BTCUSDT` |
| `--side` | required | `BUY` or `SELL` |
| `--type` | required | `MARKET` or `LIMIT` |
| `--quantity` | required | Order size, e.g. `0.001` |
| `--price` | — | Limit price (LIMIT orders only) |
| `--interactive` | false | Launch interactive prompt mode |
| `--log-level` | `INFO` | `DEBUG` / `INFO` / `WARNING` / `ERROR` |
| `--log-dir` | `logs/` | Directory for log files |

---

## 🛡️ Error Handling

| Scenario | Behaviour |
|----------|-----------|
| Missing required flag | argparse prints usage and exits |
| Invalid side / order type | Validation error printed before any API call |
| Missing price for LIMIT | Validation error printed before any API call |
| Binance API error | Error code and message printed; logged as ERROR |
| Network failure | Clear message printed; logged as ERROR |
| Timeout | Clear message printed; logged as ERROR |

---

## 📝 Notes

- **Testnet only.** Base URL is `https://testnet.binance.vision`. Switching to production requires changing `_BASE_URL` in `bot/client.py`.
- **No python-binance dependency.** All HTTP uses the standard `requests` library.
- **Credentials** are always read from environment variables — never commit your API keys.

---

## 📄 License

MIT
