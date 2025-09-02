import unittest
import sys
import os
from decimal import Decimal

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.domain.services.tax_calculator import TaxCalculator
from src.domain.services.capital_gains_service import CapitalGainsService
from src.domain.entities.operation import Operation

class TestTaxCalculator(unittest.TestCase):
    
    def test_no_tax_on_loss(self):
        tax = TaxCalculator.calculate_tax(Decimal('-100.00'), Decimal('25000.00'))
        self.assertEqual(tax, Decimal('0'))
    
    def test_no_tax_below_threshold(self):
        tax = TaxCalculator.calculate_tax(Decimal('100.00'), Decimal('15000.00'))
        self.assertEqual(tax, Decimal('0'))
    
    def test_tax_calculation_above_threshold(self):
        tax = TaxCalculator.calculate_tax(Decimal('1000.00'), Decimal('25000.00'))
        expected_tax = Decimal('200.00')
        self.assertEqual(tax, expected_tax)

class TestCapitalGainsService(unittest.TestCase):
    
    def setUp(self):
        self.service = CapitalGainsService("test_portfolio")
    
    def test_case_1_nubank_example(self):
        operations = [
            Operation("buy", Decimal("10.00"), 100),
            Operation("sell", Decimal("15.00"), 50),
            Operation("sell", Decimal("15.00"), 50)
        ]
        
        results = self.service.process_operations(operations)
        expected_taxes = [Decimal('0'), Decimal('0'), Decimal('0')]
        actual_taxes = [result.tax for result in results]
        
        self.assertEqual(actual_taxes, expected_taxes)
