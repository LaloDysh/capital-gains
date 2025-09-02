import sys
from ..ports.input_port import InputPort
from ..ports.output_port import OutputPort
from ...domain.services.capital_gains_service import CapitalGainsService


class CalculateCapitalGainsUseCase:
    """Caso de uso principal - Calcula impuestos sobre ganancias de capital"""
    
    def __init__(self, input_port: InputPort, output_port: OutputPort):
        self.input_port = input_port
        self.output_port = output_port
        self.capital_gains_service = CapitalGainsService()
    
    def execute(self) -> None:
        """Ejecuta el caso de uso completo"""
        try:
            operations_batches = self.input_port.read_operations()
            results_batches = []
            
            for operations in operations_batches:
                results = self.capital_gains_service.process_operations(operations)
                results_batches.append(results)
            
            self.output_port.write_results(results_batches)
            
        except Exception as e:
            print(f"Error processing operations: {e}", file=sys.stderr)
            sys.exit(1)