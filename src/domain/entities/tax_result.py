from dataclasses import dataclass
from decimal import Decimal
from typing import Dict, Optional
from datetime import datetime


@dataclass
class TaxResult:
    """Value Object representando el resultado del cálculo de impuestos"""
    tax: Decimal
    operation_id: Optional[str] = None
    calculated_at: Optional[datetime] = None
    profit_before_tax: Optional[Decimal] = None
    total_operation_amount: Optional[Decimal] = None
    
    def __post_init__(self):
        if self.calculated_at is None:
            self.calculated_at = datetime.utcnow()
    
    def to_dict(self) -> Dict[str, float]:
        return {"tax": float(self.tax)}
    
    def to_detailed_dict(self) -> Dict[str, any]:
        return {
            "tax": float(self.tax),
            "operation_id": self.operation_id,
            "calculated_at": self.calculated_at.isoformat() if self.calculated_at else None,
            "profit_before_tax": float(self.profit_before_tax) if self.profit_before_tax else None,
            "total_operation_amount": float(self.total_operation_amount) if self.total_operation_amount else None
        }
