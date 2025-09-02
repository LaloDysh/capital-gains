import unittest
import sys
import os
from decimal import Decimal

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.domain.entities.operation import Operation
from src.domain.services.capital_gains_service import CapitalGainsService

class TestNubankCases(unittest.TestCase):
    
    def test_nubank_case_1(self):
        operations = [
            Operation("buy", Decimal("10.00"), 100),
            Operation("sell", Decimal("15.00"), 50),
            Operation("sell", Decimal("15.00"), 50)
        ]
        
        service = CapitalGainsService()
        results = service.process_operations(operations)
        taxes = [float(result.tax) for result in results]
        
        self.assertEqual(taxes, [0.0, 0.0, 0.0])
    
    def test_nubank_case_2(self):
        operations = [
            Operation("buy", Decimal("10.00"), 10000),
            Operation("sell", Decimal("20.00"), 5000),
            Operation("sell", Decimal("5.00"), 5000)
        ]
        
        service = CapitalGainsService()
        results = service.process_operations(operations)
        taxes = [float(result.tax) for result in results]
        
        self.assertEqual(taxes, [0.0, 10000.0, 0.0])
    
    def test_nubank_case_9(self):
        operations = [
            Operation("buy", Decimal("5000.00"), 10),
            Operation("sell", Decimal("4000.00"), 5),
            Operation("buy", Decimal("15000.00"), 5),
            Operation("buy", Decimal("4000.00"), 2),
            Operation("buy", Decimal("23000.00"), 2),
            Operation("sell", Decimal("20000.00"), 1),
            Operation("sell", Decimal("12000.00"), 10),
            Operation("sell", Decimal("15000.00"), 3)
        ]
        
        service = CapitalGainsService()
        results = service.process_operations(operations)
        taxes = [float(result.tax) for result in results]
        
        expected = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1000.0, 2400.0]
        self.assertEqual(taxes, expected)
