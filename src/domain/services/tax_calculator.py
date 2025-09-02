from decimal import Decimal, ROUND_HALF_UP


class TaxCalculator:
    """Domain Service - Maneja la lógica de cálculo de impuestos"""
    
    TAX_RATE = Decimal('0.20')  # 20%
    TAX_EXEMPTION_THRESHOLD = Decimal('20000.00')  # $20,000
    
    @classmethod
    def calculate_tax(cls, profit: Decimal, total_operation_amount: Decimal) -> Decimal:
        """Calcula el impuesto basado en la ganancia y el monto total de operación"""
        if total_operation_amount <= cls.TAX_EXEMPTION_THRESHOLD:
            return Decimal('0')
        
        if profit <= 0:
            return Decimal('0')
        
        tax = profit * cls.TAX_RATE
        return cls._round_to_cents(tax)
    
    @staticmethod
    def _round_to_cents(amount: Decimal) -> Decimal:
        """Redondea al centavo más cercano"""
        return amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
