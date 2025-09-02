from decimal import Decimal, ROUND_HALF_UP
from typing import Optional
from datetime import datetime


class Portfolio:
    """Aggregate Root - Maneja el estado del portafolio - VERSIÓN FINAL CORREGIDA"""
    
    def __init__(self, portfolio_id: Optional[str] = None):
        self.portfolio_id = portfolio_id or f"portfolio_{datetime.utcnow().timestamp()}"
        self._stocks_quantity: int = 0
        self._weighted_average_price: Decimal = Decimal('0')
        self._accumulated_losses: Decimal = Decimal('0')
        self._created_at: datetime = datetime.utcnow()
        self._updated_at: datetime = datetime.utcnow()
    
    @property
    def stocks_quantity(self) -> int:
        return self._stocks_quantity
    
    @property
    def weighted_average_price(self) -> Decimal:
        return self._weighted_average_price
    
    @property
    def accumulated_losses(self) -> Decimal:
        return self._accumulated_losses
    
    @property
    def created_at(self) -> datetime:
        return self._created_at
    
    @property
    def updated_at(self) -> datetime:
        return self._updated_at
    
    def buy_stocks(self, quantity: int, unit_cost: Decimal) -> None:
        """Compra acciones y actualiza el precio promedio ponderado"""
        if self._stocks_quantity == 0:
            self._weighted_average_price = unit_cost
        else:
            # Calcular el nuevo precio promedio ponderado
            total_current_value = self._stocks_quantity * self._weighted_average_price
            total_new_value = quantity * unit_cost
            total_quantity = self._stocks_quantity + quantity
            
            self._weighted_average_price = (total_current_value + total_new_value) / total_quantity
            # Redondear a 2 decimales para evitar problemas de precisión
            self._weighted_average_price = self._weighted_average_price.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        
        self._stocks_quantity += quantity
        self._updated_at = datetime.utcnow()
    
    def sell_stocks(self, quantity: int, unit_cost: Decimal, total_operation_amount: Decimal) -> tuple[Decimal, Decimal]:
        """
        Vende acciones y retorna (ganancia_gravable, ganancia_bruta)
        
        La ganancia_gravable considera las pérdidas acumuladas solo si el monto total > $20,000
        La ganancia_bruta es la ganancia/pérdida sin considerar el umbral de $20,000
        """
        if quantity > self._stocks_quantity:
            raise ValueError("Cannot sell more stocks than owned")
        
        # Calcular ganancia/pérdida bruta basada en el precio promedio ponderado actual
        profit_or_loss_gross = (unit_cost - self._weighted_average_price) * quantity
        
        self._stocks_quantity -= quantity
        self._updated_at = datetime.utcnow()
        
        # Si es una pérdida, siempre se acumula independientemente del monto de operación
        if profit_or_loss_gross < 0:
            loss_amount = abs(profit_or_loss_gross)
            self._accumulated_losses += loss_amount
            return Decimal('0'), profit_or_loss_gross  # No hay ganancia gravable
        
        # Si es ganancia y el monto total <= $20,000, no se gravan impuestos
        # pero tampoco se deducen pérdidas acumuladas
        if total_operation_amount <= Decimal('20000.00'):
            return Decimal('0'), profit_or_loss_gross  # Ganancia no gravable por monto bajo
        
        # Si es ganancia y el monto total > $20,000, aplicar lógica de pérdidas acumuladas
        if self._accumulated_losses > 0:
            if profit_or_loss_gross <= self._accumulated_losses:
                # La ganancia se compensa completamente con pérdidas
                self._accumulated_losses -= profit_or_loss_gross
                return Decimal('0'), profit_or_loss_gross
            else:
                # La ganancia supera las pérdidas acumuladas
                net_profit = profit_or_loss_gross - self._accumulated_losses
                self._accumulated_losses = Decimal('0')
                return net_profit, profit_or_loss_gross
        else:
            # Ganancia sin pérdidas acumuladas
            return profit_or_loss_gross, profit_or_loss_gross
    
    def reset(self) -> None:
        """Reinicia el estado del portafolio"""
        self._stocks_quantity = 0
        self._weighted_average_price = Decimal('0')
        self._accumulated_losses = Decimal('0')
        self._updated_at = datetime.utcnow()
    
    def to_dict(self) -> dict:
        """Convierte el portafolio a diccionario para persistencia"""
        return {
            "portfolio_id": self.portfolio_id,
            "stocks_quantity": self._stocks_quantity,
            "weighted_average_price": float(self._weighted_average_price),
            "accumulated_losses": float(self._accumulated_losses),
            "created_at": self._created_at.isoformat(),
            "updated_at": self._updated_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Portfolio':
        """Crea un portafolio desde un diccionario"""
        portfolio = cls(portfolio_id=data["portfolio_id"])
        portfolio._stocks_quantity = data["stocks_quantity"]
        portfolio._weighted_average_price = Decimal(str(data["weighted_average_price"]))
        portfolio._accumulated_losses = Decimal(str(data["accumulated_losses"]))
        portfolio._created_at = datetime.fromisoformat(data["created_at"])
        portfolio._updated_at = datetime.fromisoformat(data["updated_at"])
        return portfolio