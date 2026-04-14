#!/usr/bin/env python3
"""CLI entry point for the trading bot."""

import sys
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

from bot.logging_config import setup_logging
from bot.orders import OrderManager, OrderPlacementError
from bot.validators import ValidationError
from bot.client import BinanceFuturesClient

# Initialize Typer app
app = typer.Typer(
    help="Binance Futures Testnet Trading Bot",
    rich_markup_mode="rich"
)

# Initialize Rich console
console = Console()


def print_success(message: str):
    """Print success message."""
    console.print(f"[bold green]✓[/bold green] {message}")


def print_error(message: str):
    """Print error message."""
    console.print(f"[bold red]✗[/bold red] {message}")


def print_info(message: str):
    """Print info message."""
    console.print(f"[bold blue]ℹ[/bold blue] {message}")


def display_order_result(result: dict):
    """Display order result in a formatted table."""
    if result["success"]:
        print_success(result["message"])
        
        # Order Summary Table
        summary_table = Table(title="Order Summary", show_header=False)
        summary_table.add_column("Field", style="cyan")
        summary_table.add_column("Value", style="green")
        
        summary = result["order_summary"]
        for key, value in summary.items():
            summary_table.add_row(key.replace("_", " ").title(), str(value))
        
        console.print(summary_table)
        
        # Response Details Table
        if result["response"]:
            response_table = Table(title="Order Response Details", show_header=False)
            response_table.add_column("Field", style="cyan")
            response_table.add_column("Value", style="magenta")
            
            response = result["response"]
            key_fields = [
                "orderId", "status", "side", "type", 
                "origQty", "executedQty", "price", "avgPrice"
            ]
            
            for key in key_fields:
                if key in response:
                    response_table.add_row(key, str(response[key]))
            
            console.print(response_table)
    else:
        print_error(result["message"])


@app.command()
def market(
    symbol: str = typer.Argument(..., help="Trading symbol (e.g., BTCUSDT)"),
    side: str = typer.Argument(..., help="Order side: BUY or SELL"),
    quantity: str = typer.Argument(..., help="Order quantity"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable verbose output")
):
    """Place a market order."""
    # Setup logging
    log_level = "DEBUG" if verbose else "INFO"
    setup_logging(log_level=log_level)
    
    print_info(f"Placing MARKET {side} order for {quantity} {symbol}")
    
    try:
        manager = OrderManager()
        result = manager.place_order(
            symbol=symbol,
            side=side,
            order_type="MARKET",
            quantity=quantity
        )
        display_order_result(result)
        
    except ValidationError as e:
        print_error(f"Validation error: {e}")
        raise typer.Exit(1)
    except OrderPlacementError as e:
        print_error(f"Order placement failed: {e}")
        raise typer.Exit(1)
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        raise typer.Exit(1)


@app.command()
def limit(
    symbol: str = typer.Argument(..., help="Trading symbol (e.g., BTCUSDT)"),
    side: str = typer.Argument(..., help="Order side: BUY or SELL"),
    quantity: str = typer.Argument(..., help="Order quantity"),
    price: str = typer.Argument(..., help="Limit price"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable verbose output")
):
    """Place a limit order."""
    # Setup logging
    log_level = "DEBUG" if verbose else "INFO"
    setup_logging(log_level=log_level)
    
    print_info(f"Placing LIMIT {side} order for {quantity} {symbol} @ {price}")
    
    try:
        manager = OrderManager()
        result = manager.place_order(
            symbol=symbol,
            side=side,
            order_type="LIMIT",
            quantity=quantity,
            price=price
        )
        display_order_result(result)
        
    except ValidationError as e:
        print_error(f"Validation error: {e}")
        raise typer.Exit(1)
    except OrderPlacementError as e:
        print_error(f"Order placement failed: {e}")
        raise typer.Exit(1)
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        raise typer.Exit(1)


@app.command()
def stop_limit(
    symbol: str = typer.Argument(..., help="Trading symbol (e.g., BTCUSDT)"),
    side: str = typer.Argument(..., help="Order side: BUY or SELL"),
    quantity: str = typer.Argument(..., help="Order quantity"),
    price: str = typer.Argument(..., help="Limit price (execution price)"),
    stop_price: str = typer.Argument(..., help="Stop trigger price"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable verbose output")
):
    """Place a stop-limit order."""
    # Setup logging
    log_level = "DEBUG" if verbose else "INFO"
    setup_logging(log_level=log_level)
    
    print_info(
        f"Placing STOP-LIMIT {side} order for {quantity} {symbol} "
        f"@ {price} (stop: {stop_price})"
    )
    
    try:
        manager = OrderManager()
        result = manager.place_order(
            symbol=symbol,
            side=side,
            order_type="STOP_LIMIT",
            quantity=quantity,
            price=price,
            stop_price=stop_price
        )
        display_order_result(result)
        
    except ValidationError as e:
        print_error(f"Validation error: {e}")
        raise typer.Exit(1)
    except OrderPlacementError as e:
        print_error(f"Order placement failed: {e}")
        raise typer.Exit(1)
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        raise typer.Exit(1)


@app.command()
def test_connection(
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable verbose output")
):
    """Test connection to Binance Futures Testnet."""
    log_level = "DEBUG" if verbose else "INFO"
    setup_logging(log_level=log_level)
    
    print_info("Testing connection to Binance Futures Testnet...")
    
    try:
        client = BinanceFuturesClient()
        if client.test_connection():
            print_success("Connection successful!")
            
            # Try to get account info
            try:
                account = client.get_account_info()
                print_info(f"Account assets: {len(account.get('assets', []))}")
                print_info(f"Open positions: {len(account.get('positions', []))}")
            except Exception as e:
                print_error(f"Could not retrieve account info: {e}")
                
    except Exception as e:
        print_error(f"Connection failed: {e}")
        raise typer.Exit(1)


@app.callback()
def main(
    version: bool = typer.Option(False, "--version", help="Show version")
):
    """Binance Futures Testnet Trading Bot CLI.
    
    A CLI tool for placing orders on Binance Futures Testnet.
    
    [bold]Prerequisites:[/bold]
    1. Register at https://testnet.binancefuture.com
    2. Get API credentials
    3. Set BINANCE_API_KEY and BINANCE_SECRET_KEY environment variables
    """
    if version:
        console.print("[bold]Trading Bot[/bold] version 1.0.0")
        raise typer.Exit()


if __name__ == "__main__":
    app()
