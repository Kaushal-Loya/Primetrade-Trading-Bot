"""Order placement logic for the trading bot."""

from decimal import Decimal
from typing import Dict, Any, Optional

from .client import BinanceFuturesClient
from .validators import validate_all, ValidationError
from .logging_config import get_logger

logger = get_logger()


class OrderManager:
    """Manages order placement and tracking."""
    
    def __init__(self, client: Optional[BinanceFuturesClient] = None):
        """Initialize the order manager.
        
        Args:
            client: Binance client instance (creates new if None)
        """
        self.client = client or BinanceFuturesClient()
        logger.info("OrderManager initialized")
    
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: Optional[str] = None,
        stop_price: Optional[str] = None
    ) -> Dict[str, Any]:
        """Place an order with validation.
        
        Args:
            symbol: Trading symbol (e.g., BTCUSDT)
            side: BUY or SELL
            order_type: MARKET, LIMIT, or STOP_LIMIT
            quantity: Order quantity
            price: Order price (required for LIMIT/STOP_LIMIT)
            stop_price: Stop trigger price (required for STOP_LIMIT)
            
        Returns:
            Order result dictionary with summary and response
        """
        # Validate inputs
        try:
            validated = validate_all(symbol, side, order_type, quantity, price, stop_price)
            logger.info(f"Input validation passed for {order_type} order")
        except ValidationError as e:
            logger.error(f"Validation failed: {e}")
            raise
        
        # Extract validated values
        symbol = validated["symbol"]
        side = validated["side"]
        order_type = validated["order_type"]
        qty = validated["quantity"]
        price_val = validated["price"]
        stop_val = validated["stop_price"]
        
        # Build order summary
        order_summary = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": str(qty)
        }
        
        if price_val:
            order_summary["price"] = str(price_val)
        if stop_val:
            order_summary["stop_price"] = str(stop_val)
        
        logger.info(f"Order request summary: {order_summary}")
        
        # Place order based on type
        try:
            if order_type == "MARKET":
                response = self.client.place_market_order(symbol, side, qty)
            elif order_type == "LIMIT":
                response = self.client.place_limit_order(symbol, side, qty, price_val)
            elif order_type == "STOP_LIMIT":
                response = self.client.place_stop_limit_order(
                    symbol, side, qty, price_val, stop_val
                )
            else:
                raise ValueError(f"Unsupported order type: {order_type}")
            
            # Build result
            result = {
                "success": True,
                "order_summary": order_summary,
                "response": self._format_response(response),
                "message": f"{order_type} order placed successfully"
            }
            
            logger.info(f"Order placed successfully: {result['response']['orderId']}")
            return result
            
        except Exception as e:
            logger.error(f"Failed to place order: {e}")
            result = {
                "success": False,
                "order_summary": order_summary,
                "response": None,
                "message": f"Failed to place order: {str(e)}"
            }
            raise OrderPlacementError(result["message"]) from e
    
    def _format_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """Format API response for display.
        
        Args:
            response: Raw API response
            
        Returns:
            Formatted response with key fields
        """
        formatted = {
            "orderId": response.get("orderId"),
            "clientOrderId": response.get("clientOrderId"),
            "symbol": response.get("symbol"),
            "status": response.get("status"),
            "side": response.get("side"),
            "type": response.get("type"),
            "timeInForce": response.get("timeInForce"),
        }
        
        # Add quantity info
        if "origQty" in response:
            formatted["origQty"] = response["origQty"]
        if "executedQty" in response:
            formatted["executedQty"] = response["executedQty"]
        
        # Add price info
        if "price" in response:
            formatted["price"] = response["price"]
        if "avgPrice" in response:
            formatted["avgPrice"] = response["avgPrice"]
        if "stopPrice" in response:
            formatted["stopPrice"] = response["stopPrice"]
        
        # Add timestamps
        if "time" in response:
            formatted["time"] = response["time"]
        if "updateTime" in response:
            formatted["updateTime"] = response["updateTime"]
        
        return formatted
    
    def get_order_details(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """Get detailed order information.
        
        Args:
            symbol: Trading symbol
            order_id: Order ID
            
        Returns:
            Order details
        """
        try:
            status = self.client.get_order_status(symbol, order_id)
            logger.info(f"Retrieved details for order {order_id}")
            return self._format_response(status)
        except Exception as e:
            logger.error(f"Failed to get order details: {e}")
            raise


class OrderPlacementError(Exception):
    """Custom exception for order placement failures."""
    pass
