"""Input validation for trading bot commands."""

import re
from typing import Optional
from decimal import Decimal, InvalidOperation


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


# Valid trading symbols (common USDT-M futures pairs)
VALID_SYMBOLS = {
    "BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "ADAUSDT",
    "XRPUSDT", "DOTUSDT", "DOGEUSDT", "AVAXUSDT", "LINKUSDT",
    "LTCUSDT", "MATICUSDT", "UNIUSDT", "ATOMUSDT", "ETCUSDT"
}

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}


def validate_symbol(symbol: str) -> str:
    """Validate trading symbol.
    
    Args:
        symbol: Trading pair symbol (e.g., BTCUSDT)
        
    Returns:
        Uppercase validated symbol
        
    Raises:
        ValidationError: If symbol is invalid
    """
    if not symbol:
        raise ValidationError("Symbol cannot be empty")
    
    symbol = symbol.upper().strip()
    
    # Check format: should end with USDT
    if not symbol.endswith("USDT"):
        raise ValidationError(f"Invalid symbol '{symbol}'. Must be a USDT-M futures pair (e.g., BTCUSDT)")
    
    # Validate alphanumeric
    if not re.match(r'^[A-Z0-9]+$', symbol):
        raise ValidationError(f"Symbol '{symbol}' contains invalid characters")
    
    return symbol


def validate_side(side: str) -> str:
    """Validate order side.
    
    Args:
        side: Order side (BUY or SELL)
        
    Returns:
        Uppercase validated side
        
    Raises:
        ValidationError: If side is invalid
    """
    if not side:
        raise ValidationError("Side cannot be empty")
    
    side = side.upper().strip()
    
    if side not in VALID_SIDES:
        raise ValidationError(f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}")
    
    return side


def validate_order_type(order_type: str) -> str:
    """Validate order type.
    
    Args:
        order_type: Order type (MARKET, LIMIT, STOP_LIMIT)
        
    Returns:
        Uppercase validated order type
        
    Raises:
        ValidationError: If order type is invalid
    """
    if not order_type:
        raise ValidationError("Order type cannot be empty")
    
    order_type = order_type.upper().strip()
    
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be one of: {', '.join(VALID_ORDER_TYPES)}"
        )
    
    return order_type


def validate_quantity(quantity: str) -> Decimal:
    """Validate order quantity.
    
    Args:
        quantity: Order quantity as string
        
    Returns:
        Validated quantity as Decimal
        
    Raises:
        ValidationError: If quantity is invalid
    """
    if not quantity:
        raise ValidationError("Quantity cannot be empty")
    
    try:
        qty = Decimal(str(quantity))
    except InvalidOperation:
        raise ValidationError(f"Invalid quantity '{quantity}'. Must be a valid number")
    
    if qty <= 0:
        raise ValidationError(f"Quantity must be positive, got {qty}")
    
    # Check reasonable precision (max 8 decimal places)
    if qty.as_tuple().exponent < -8:
        raise ValidationError(f"Quantity exceeds maximum precision (8 decimal places)")
    
    return qty


def validate_price(price: Optional[str], order_type: str) -> Optional[Decimal]:
    """Validate order price.
    
    Args:
        price: Order price as string (required for LIMIT and STOP_LIMIT)
        order_type: Type of order
        
    Returns:
        Validated price as Decimal, or None for MARKET orders
        
    Raises:
        ValidationError: If price is invalid or missing when required
    """
    order_type = order_type.upper()
    
    # MARKET orders don't need price
    if order_type == "MARKET":
        if price:
            raise ValidationError("Price should not be provided for MARKET orders")
        return None
    
    # LIMIT and STOP_LIMIT require price
    if not price:
        raise ValidationError(f"Price is required for {order_type} orders")
    
    try:
        price_val = Decimal(str(price))
    except InvalidOperation:
        raise ValidationError(f"Invalid price '{price}'. Must be a valid number")
    
    if price_val <= 0:
        raise ValidationError(f"Price must be positive, got {price_val}")
    
    # Check reasonable precision (max 8 decimal places)
    if price_val.as_tuple().exponent < -8:
        raise ValidationError(f"Price exceeds maximum precision (8 decimal places)")
    
    return price_val


def validate_stop_price(stop_price: Optional[str], order_type: str) -> Optional[Decimal]:
    """Validate stop price for stop-limit orders.
    
    Args:
        stop_price: Stop trigger price as string (required for STOP_LIMIT)
        order_type: Type of order
        
    Returns:
        Validated stop price as Decimal, or None for non-stop orders
        
    Raises:
        ValidationError: If stop price is invalid or missing when required
    """
    order_type = order_type.upper()
    
    # Only STOP_LIMIT needs stop_price
    if order_type != "STOP_LIMIT":
        if stop_price:
            raise ValidationError("Stop price should only be provided for STOP_LIMIT orders")
        return None
    
    if not stop_price:
        raise ValidationError("Stop price is required for STOP_LIMIT orders")
    
    try:
        stop_val = Decimal(str(stop_price))
    except InvalidOperation:
        raise ValidationError(f"Invalid stop price '{stop_price}'. Must be a valid number")
    
    if stop_val <= 0:
        raise ValidationError(f"Stop price must be positive, got {stop_val}")
    
    return stop_val


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    stop_price: Optional[str] = None
) -> dict:
    """Validate all order parameters.
    
    Args:
        symbol: Trading symbol
        side: Order side
        order_type: Order type
        quantity: Order quantity
        price: Order price (optional)
        stop_price: Stop trigger price (optional)
        
    Returns:
        Dictionary with validated values
        
    Raises:
        ValidationError: If any validation fails
    """
    validated = {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validate_order_type(order_type),
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, order_type),
        "stop_price": validate_stop_price(stop_price, order_type)
    }
    
    return validated
