import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def test_basic_math():
    assert 1 + 1 == 2

def test_imports_work():
    try:
        from src.domain.entities.operation import Operation
        from decimal import Decimal
        op = Operation("buy", Decimal("10.00"), 100)
        assert op.operation_type == "buy"
    except ImportError as e:
        assert False, f"Import failed: {e}"
