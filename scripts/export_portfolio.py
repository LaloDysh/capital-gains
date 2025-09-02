#!/usr/bin/env python3
"""
Script para exportar datos de un portafolio
"""

import sys
import json
from pathlib import Path

# Agregar src al path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.infrastructure.adapters.sqlite_repository import SQLiteRepository
from src.application.use_cases.calculate_capital_gains import CalculateCapitalGainsUseCase


def export_portfolio(portfolio_id: str = "default", output_file: str = None):
    """Exporta el historial de un portafolio"""
    repository = SQLiteRepository("capital_gains.db")
    
    use_case = CalculateCapitalGainsUseCase(
        input_port=None,
        output_port=None,
        operation_repository=repository,
        tax_result_repository=repository,
        portfolio_repository=repository,
        portfolio_id=portfolio_id
    )
    
    history = use_case.get_portfolio_history()
    
    if output_file:
        with open(output_file, 'w') as f:
            json.dump(history, f, indent=2)
        print(f"Portfolio history exported to: {output_file}")
    else:
        print(json.dumps(history, indent=2))


if __name__ == "__main__":
    portfolio_id = sys.argv[1] if len(sys.argv) > 1 else "default"
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    export_portfolio(portfolio_id, output_file)