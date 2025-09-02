import sys
from src.infrastructure.adapters.stdin_input_adapter import StdinInputAdapter
from src.infrastructure.adapters.stdout_output_adapter import StdoutOutputAdapter
from src.infrastructure.adapters.sqlite_repository import SQLiteRepository
from src.application.use_cases.calculate_capital_gains_with_persistence import CalculateCapitalGainsWithPersistenceUseCase


def main():
    """Punto de entrada principal con persistencia"""
    # Configurar adaptadores
    input_adapter = StdinInputAdapter()
    output_adapter = StdoutOutputAdapter()
    
    # Configurar repositorio
    repository = SQLiteRepository("capital_gains.db")
    
    # Crear caso de uso
    use_case = CalculateCapitalGainsWithPersistenceUseCase(
        input_port=input_adapter,
        output_port=output_adapter,
        operation_repository=repository,
        tax_result_repository=repository,
        portfolio_repository=repository
    )
    
    # Ejecutar
    use_case.execute()


def show_portfolio_history(portfolio_id: str = "default"):
    """Muestra el historial de un portafolio"""
    repository = SQLiteRepository("capital_gains.db")
    
    use_case = CalculateCapitalGainsWithPersistenceUseCase(
        input_port=None,
        output_port=None,
        operation_repository=repository,
        tax_result_repository=repository,
        portfolio_repository=repository,
        portfolio_id=portfolio_id
    )
    
    history = use_case.get_portfolio_history()
    
    import json
    print(json.dumps(history, indent=2))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--history":
        portfolio_id = sys.argv[2] if len(sys.argv) > 2 else "default"
        show_portfolio_history(portfolio_id)
    else:
        main()