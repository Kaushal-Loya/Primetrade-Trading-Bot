"""Binance Futures Testnet client wrapper."""

import os
from typing import Optional, Dict, Any
from decimal import Decimal

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException
from dotenv import load_dotenv

from .logging_config import get_logger

# Load environment variables
load_dotenv()

logger = get_logger()


class BinanceFuturesClient:
    """Wrapper for Binance Futures Testnet API client."""
    
    TESTNET_BASE_URL = "https://testnet.binancefuture.com"
    
    def __init__(self, api_key: Optional[str] = None, api_secret: Optional[str] = None):
        """Initialize the Binance Futures client.
        
        Args:
            api_key: Binance API key (defaults to BINANCE_API_KEY env var)
            api_secret: Binance API secret (defaults to BINANCE_SECRET_KEY env var)
            
        Raises:
            ValueError: If API credentials are not provided
        """
        self.api_key = api_key or os.getenv("BINANCE_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_SECRET_KEY")
        
        if not self.api_key or not self.api_secret:
            raise ValueError(
                "Binance API credentials not found. "
                "Set BINANCE_API_KEY and BINANCE_SECRET_KEY environment variables "
                "or pass them directly."
            )
        
        # Initialize client with testnet settings
        self.client = Client(
            api_key=self.api_key,
            api_secret=self.api_secret,
            testnet=True
        )
        
        # Override base URL for futures testnet
        self.client.FUTURES_URL = self.TESTNET_BASE_URL
        self.client.FAPI_URL = self.TESTNET_BASE_URL
        
        logger.info("Binance Futures Testnet client initialized")
    
    def test_connection(self) -> bool:
        """Test API connection by pinging the server.
        
        Returns:
            True if connection successful
            
        Raises:
            Exception: If connection fails
        """
        try:
            # Use futures_ping instead of ping for futures testnet
            self.client.futures_ping()
            logger.info("Successfully connected to Binance Futures Testnet")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Binance Futures Testnet: {e}")
            raise
    
    def get_account_info(self) -> Dict[str, Any]:
        """Get futures account information.
        
        Returns:
            Account information dictionary
        """
        try:
            account = self.client.futures_account()
            logger.info("Retrieved account information")
            return account
        except Exception as e:
            logger.error(f"Failed to get account info: {e}")
            raise
    
    def get_symbol_price(self, symbol: str) -> Decimal:
        """Get current price for a symbol.
        
        Args:
            symbol: Trading pair symbol
            
        Returns:
            Current price as Decimal
        """
        try:
            ticker = self.client.futures_symbol_ticker(symbol=symbol)
            price = Decimal(str(ticker['price']))
            logger.debug(f"Current price for {symbol}: {price}")
            return price
        except Exception as e:
            logger.error(f"Failed to get price for {symbol}: {e}")
            raise
    
    def place_market_order(
        self,
        symbol: str,
        side: str,
        quantity: Decimal
    ) -> Dict[str, Any]:
        """Place a market order.
        
        Args:
            symbol: Trading pair symbol
            side: BUY or SELL
            quantity: Order quantity
            
        Returns:
            Order response from API
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": "MARKET",
            "quantity": float(quantity)
        }
        
        logger.info(f"Placing MARKET order: {side} {quantity} {symbol}")
        logger.debug(f"Order params: {params}")
        
        try:
            response = self.client.futures_create_order(**params)
            logger.info(f"Market order placed successfully: {response.get('orderId')}")
            return response
        except BinanceAPIException as e:
            logger.error(f"Binance API error: {e.message} (Code: {e.code})")
            raise
        except Exception as e:
            logger.error(f"Unexpected error placing market order: {e}")
            raise
    
    def place_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: Decimal,
        price: Decimal,
        time_in_force: str = "GTC"
    ) -> Dict[str, Any]:
        """Place a limit order.
        
        Args:
            symbol: Trading pair symbol
            side: BUY or SELL
            quantity: Order quantity
            price: Limit price
            time_in_force: Time in force (GTC, IOC, FOK)
            
        Returns:
            Order response from API
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": "LIMIT",
            "timeInForce": time_in_force,
            "quantity": float(quantity),
            "price": float(price)
        }
        
        logger.info(f"Placing LIMIT order: {side} {quantity} {symbol} @ {price}")
        logger.debug(f"Order params: {params}")
        
        try:
            response = self.client.futures_create_order(**params)
            logger.info(f"Limit order placed successfully: {response.get('orderId')}")
            return response
        except BinanceAPIException as e:
            logger.error(f"Binance API error: {e.message} (Code: {e.code})")
            raise
        except Exception as e:
            logger.error(f"Unexpected error placing limit order: {e}")
            raise
    
    def place_stop_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: Decimal,
        price: Decimal,
        stop_price: Decimal,
        time_in_force: str = "GTC"
    ) -> Dict[str, Any]:
        """Place a stop-limit order.
        
        Args:
            symbol: Trading pair symbol
            side: BUY or SELL
            quantity: Order quantity
            price: Limit price (execution price)
            stop_price: Trigger price
            time_in_force: Time in force (GTC, IOC, FOK)
            
        Returns:
            Order response from API
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": "STOP",
            "timeInForce": time_in_force,
            "quantity": float(quantity),
            "price": float(price),
            "stopPrice": float(stop_price)
        }
        
        logger.info(
            f"Placing STOP-LIMIT order: {side} {quantity} {symbol} "
            f"@ {price} (stop: {stop_price})"
        )
        logger.debug(f"Order params: {params}")
        
        try:
            response = self.client.futures_create_order(**params)
            logger.info(f"Stop-limit order placed successfully: {response.get('orderId')}")
            return response
        except BinanceAPIException as e:
            logger.error(f"Binance API error: {e.message} (Code: {e.code})")
            raise
        except Exception as e:
            logger.error(f"Unexpected error placing stop-limit order: {e}")
            raise
    
    def get_order_status(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """Get status of an order.
        
        Args:
            symbol: Trading pair symbol
            order_id: Order ID
            
        Returns:
            Order status dictionary
        """
        try:
            status = self.client.futures_get_order(
                symbol=symbol,
                orderId=order_id
            )
            logger.info(f"Retrieved order status for {order_id}: {status.get('status')}")
            return status
        except Exception as e:
            logger.error(f"Failed to get order status: {e}")
            raise
    
    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """Cancel an open order.
        
        Args:
            symbol: Trading pair symbol
            order_id: Order ID
            
        Returns:
            Cancel response
        """
        try:
            response = self.client.futures_cancel_order(
                symbol=symbol,
                orderId=order_id
            )
            logger.info(f"Cancelled order {order_id}")
            return response
        except Exception as e:
            logger.error(f"Failed to cancel order: {e}")
            raise
