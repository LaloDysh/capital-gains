from dataclasses import dataclass
from decimal import Decimal
from typing import Optional
from datetime import datetime


@dataclass
class Operation:
    """Value Object representando una operación de compra/venta"""
    operation_type: str  # "buy" or "sell"
    unit_cost: Decimal
    quantity: int
    timestamp: Optional[datetime] = None
    operation_id: Optional[str] = None
    
    def __post_init__(self):
        if self.operation_type not in ["buy", "sell"]:
            raise ValueError("Operation type must be 'buy' or 'sell'")
        if self.unit_cost < 0:
            raise ValueError("Unit cost cannot be negative")
        if self.quantity <= 0:
            raise ValueError("Quantity must be positive")
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()
