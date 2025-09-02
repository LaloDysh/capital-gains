import unittest
import sys
import os
from decimal import Decimal
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.domain.entities.operation import Operation
from src.domain.entities.portfolio import Portfolio
from src.domain.entities.tax_result import TaxResult

class TestOperation(unittest.TestCase):
    
    def test_valid_operation_creation(self):
        op = Operation("buy", Decimal("10.00"), 100)
        self.assertEqual(op.operation_type, "buy")
        self.assertEqual(op.unit_cost, Decimal("10.00"))
        self.assertEqual(op.quantity, 100)
    
    def test_invalid_operation_type(self):
        with self.assertRaises(ValueError):
            Operation("invalid", Decimal("10.00"), 100)

class TestPortfolio(unittest.TestCase):
    
    def setUp(self):
        self.portfolio = Portfolio("test_portfolio")
    
    def test_initial_state(self):
        self.assertEqual(self.portfolio.stocks_quantity, 0)
        self.assertEqual(self.portfolio.weighted_average_price, Decimal('0'))
    
    def test_buy_stocks_first_time(self):
        self.portfolio.buy_stocks(100, Decimal('10.00'))
        self.assertEqual(self.portfolio.stocks_quantity, 100)
        self.assertEqual(self.portfolio.weighted_average_price, Decimal('10.00'))

class TestTaxResult(unittest.TestCase):
    
    def test_tax_result_creation(self):
        result = TaxResult(tax=Decimal("100.00"))
        self.assertEqual(result.tax, Decimal("100.00"))
        
    def test_to_dict_conversion(self):
        result = TaxResult(tax=Decimal("100.00"))
        data = result.to_dict()
        self.assertEqual(data["tax"], 100.0)
