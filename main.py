from src.application.use_cases.calculate_capital_gains import CalculateCapitalGainsUseCase
from src.infrastructure.adapters.stdin_input_adapter import StdinInputAdapter
from src.infrastructure.adapters.stdout_output_adapter import StdoutOutputAdapter


def main():
    """Punto de entrada principal de la aplicación"""
    input_adapter = StdinInputAdapter()
    output_adapter = StdoutOutputAdapter()
    
    use_case = CalculateCapitalGainsUseCase(input_adapter, output_adapter)
    use_case.execute()


if __name__ == "__main__":
    main()