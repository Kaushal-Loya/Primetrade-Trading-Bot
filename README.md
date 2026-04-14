# Binance Futures Testnet Trading Bot

A Python CLI application for placing orders on Binance Futures Testnet (USDT-M) with proper logging, error handling, and clean architecture.

## Features

- **Order Types**: Market, Limit, and Stop-Limit orders
- **CLI Interface**: User-friendly commands with Typer and Rich formatting
- **Input Validation**: Comprehensive validation for all parameters
- **Error Handling**: Graceful handling of API and network errors
- **Logging**: Structured logging to files with rotation
- **Clean Architecture**: Separated client, validation, and CLI layers

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py        # Binance API client wrapper
│   ├── orders.py        # Order placement logic
│   ├── validators.py    # Input validation
│   └── logging_config.py # Logging configuration
├── cli.py               # CLI entry point
├── logs/                # Log files directory
├── .env.example         # Environment variables template
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup

### 1. Clone/Navigate to the Project

```bash
cd trading_bot
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Credentials

1. Register at [Binance Futures Testnet](https://testnet.binancefuture.com)
2. Generate API credentials
3. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
4. Edit `.env` and add your credentials:
   ```
   BINANCE_API_KEY=your_api_key_here
   BINANCE_SECRET_KEY=your_secret_key_here
   ```

## Usage

### Test Connection

Verify API credentials and connection:

```bash
python cli.py test-connection
```

### Place Market Order

```bash
python cli.py market BTCUSDT BUY 0.01
```

### Place Limit Order

```bash
python cli.py limit BTCUSDT BUY 0.01 50000
```

### Place Stop-Limit Order

```bash
python cli.py stop-limit BTCUSDT BUY 0.01 50000 51000
```

### Enable Verbose Logging

Add `-v` or `--verbose` to any command:

```bash
python cli.py market BTCUSDT BUY 0.01 --verbose
```

## Command Reference

| Command | Description | Arguments |
|---------|-------------|-----------|
| `market` | Place market order | `SYMBOL SIDE QUANTITY` |
| `limit` | Place limit order | `SYMBOL SIDE QUANTITY PRICE` |
| `stop-limit` | Place stop-limit order | `SYMBOL SIDE QUANTITY PRICE STOP_PRICE` |
| `test-connection` | Test API connection | None |

### Argument Details

- **SYMBOL**: Trading pair (e.g., BTCUSDT, ETHUSDT)
- **SIDE**: BUY or SELL
- **QUANTITY**: Order quantity (e.g., 0.01)
- **PRICE**: Limit price for limit/stop-limit orders
- **STOP_PRICE**: Trigger price for stop-limit orders

## Logging

Logs are written to the `logs/` directory with timestamps:
- Log format: `YYYY-MM-DD HH:MM:SS | LEVEL | NAME | MESSAGE`
- Log files are rotated at 10MB with 5 backup files
- Console output shows INFO level and above
- Log files capture DEBUG level and above

## Error Handling

The application handles:
- Invalid input validation (symbol, side, quantity, price)
- API errors (authentication, rate limits, insufficient margin)
- Network failures (connection timeouts, DNS errors)
- Order placement failures

## Assumptions

1. **USDT-M Futures Only**: The bot only supports USDT-margined futures pairs
2. **Testnet Only**: All orders are placed on Binance Futures Testnet
3. **No Position Management**: This is an order placement tool only
4. **No Risk Management**: Users must manage their own risk and position sizes
5. **Manual Trading**: Orders are placed manually via CLI, not automated

## Example Output

### Market Order Success

```
ℹ Placing MARKET BUY order for 0.01 BTCUSDT
✓ MARKET order placed successfully

Order Summary
┌──────────┬──────────┐
│ Field    │ Value    │
├──────────┼──────────┤
│ Symbol   │ BTCUSDT  │
│ Side     │ BUY      │
│ Type     │ MARKET   │
│ Quantity │ 0.01     │
└──────────┴──────────┘

Order Response Details
┌───────────┬──────────────┐
│ Field     │ Value        │
├───────────┼──────────────┤
│ orderId   │ 123456789    │
│ status    │ FILLED       │
│ side      │ BUY          │
│ type      │ MARKET       │
│ origQty   │ 0.01         │
│ executedQty│ 0.01        │
│ avgPrice  │ 65000.50     │
└───────────┴──────────────┘
```

### Validation Error

```
ℹ Placing MARKET BUY order for -0.01 BTCUSDT
✗ Validation error: Quantity must be positive, got -0.01
```

## Development

### Code Style

The project follows PEP 8 and uses:
- Type hints for better code documentation
- Docstrings for all public functions
- Clear separation of concerns

### Running Tests

```bash
# Add tests as needed
python -m pytest tests/
```

## License

This project is for educational purposes as part of the Primetrade.ai hiring process.

## Support

For issues or questions:
1. Check the logs in `logs/` directory
2. Verify API credentials are correct
3. Ensure testnet account has sufficient funds
