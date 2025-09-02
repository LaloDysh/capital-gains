from typing import List
from decimal import Decimal
import uuid

from ..entities.operation import Operation
from ..entities.tax_result import TaxResult
from ..entities.portfolio import Portfolio
from .tax_calculator import TaxCalculator


class CapitalGainsService:
    """Application Service - Orquesta la lógica de negocio - VERSIÓN CORREGIDA"""
    
    def __init__(self, portfolio_id: str = None):
        self.portfolio = Portfolio(portfolio_id or str(uuid.uuid4()))
    
    def process_operations(self, operations: List[Operation]) -> List[TaxResult]:
        """Procesa una lista de operaciones y retorna los resultados de impuestos"""
        self.portfolio.reset()
        results = []
        
        for operation in operations:
            if operation.operation_type == "buy":
                tax_result = self._process_buy_operation(operation)
            else:  # sell
                tax_result = self._process_sell_operation(operation)
            
            results.append(tax_result)
        
        return results
    
    def _process_buy_operation(self, operation: Operation) -> TaxResult:
        """Procesa una operación de compra"""
        self.portfolio.buy_stocks(operation.quantity, operation.unit_cost)
        return TaxResult(
            tax=Decimal('0'),
            operation_id=operation.operation_id,
            profit_before_tax=Decimal('0'),
            total_operation_amount=operation.unit_cost * operation.quantity
        )
    
    def _process_sell_operation(self, operation: Operation) -> TaxResult:
        """Procesa una operación de venta"""
        total_operation_amount = operation.unit_cost * operation.quantity
        
        # Obtener ganancia gravable y ganancia bruta
        taxable_profit, gross_profit = self.portfolio.sell_stocks(
            operation.quantity, 
            operation.unit_cost, 
            total_operation_amount
        )
        
        # Calcular impuesto solo sobre la ganancia gravable
        tax = TaxCalculator.calculate_tax(taxable_profit, total_operation_amount)
        
        return TaxResult(
            tax=tax,
            operation_id=operation.operation_id,
            profit_before_tax=gross_profit,
            total_operation_amount=total_operation_amount
        )
    
    def get_portfolio_state(self) -> Portfolio:
        """Retorna el estado actual del portafolio"""
        return self.portfolio
    
    def load_portfolio_state(self, portfolio: Portfolio) -> None:
        """Carga un estado de portafolio existente"""
        self.portfolio = portfolio