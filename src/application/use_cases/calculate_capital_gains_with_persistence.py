from typing import List
import uuid

from ...domain.entities.operation import Operation
from ...domain.entities.tax_result import TaxResult
from ...domain.services.capital_gains_service import CapitalGainsService
from ...domain.ports.repository_ports import (
    OperationRepositoryPort,
    TaxResultRepositoryPort,
    PortfolioRepositoryPort
)
from ..ports.input_port import InputPort
from ..ports.output_port import OutputPort


class CalculateCapitalGainsWithPersistenceUseCase:
    """Caso de uso con persistencia - Calcula y guarda resultados"""
    
    def __init__(
        self,
        input_port: InputPort,
        output_port: OutputPort,
        operation_repository: OperationRepositoryPort,
        tax_result_repository: TaxResultRepositoryPort,
        portfolio_repository: PortfolioRepositoryPort,
        portfolio_id: str = None
    ):
        self.input_port = input_port
        self.output_port = output_port
        self.operation_repository = operation_repository
        self.tax_result_repository = tax_result_repository
        self.portfolio_repository = portfolio_repository
        self.portfolio_id = portfolio_id or str(uuid.uuid4())
        self.capital_gains_service = CapitalGainsService(self.portfolio_id)
    
    def execute(self) -> None:
        """Ejecuta el caso de uso con persistencia"""
        try:
            # Cargar estado del portafolio si existe
            existing_portfolio = self.portfolio_repository.get_portfolio_by_id(self.portfolio_id)
            if existing_portfolio:
                self.capital_gains_service.load_portfolio_state(existing_portfolio)
            
            # Leer operaciones
            operations_batches = self.input_port.read_operations()
            results_batches = []
            
            for operations in operations_batches:
                # Asignar IDs únicos a las operaciones
                for operation in operations:
                    if not operation.operation_id:
                        operation.operation_id = str(uuid.uuid4())
                
                # Procesar operaciones
                results = self.capital_gains_service.process_operations(operations)
                results_batches.append(results)
                
                # Persistir operaciones y resultados
                for operation in operations:
                    self.operation_repository.save_operation(operation)
                
                for result in results:
                    self.tax_result_repository.save_tax_result(result)
                
                # Guardar estado del portafolio
                portfolio_state = self.capital_gains_service.get_portfolio_state()
                self.portfolio_repository.save_portfolio(portfolio_state)
            
            # Enviar resultados
            self.output_port.write_results(results_batches)
            
        except Exception as e:
            print(f"Error processing operations: {e}")
            raise
    
    def get_portfolio_history(self) -> dict:
        """Obtiene el historial completo del portafolio"""
        operations = self.operation_repository.get_operations_by_portfolio_id(self.portfolio_id)
        tax_results = self.tax_result_repository.get_tax_results_by_portfolio_id(self.portfolio_id)
        portfolio = self.portfolio_repository.get_portfolio_by_id(self.portfolio_id)
        
        return {
            "portfolio": portfolio.to_dict() if portfolio else None,
            "operations": [
                {
                    "operation_id": op.operation_id,
                    "operation_type": op.operation_type,
                    "unit_cost": float(op.unit_cost),
                    "quantity": op.quantity,
                    "timestamp": op.timestamp.isoformat()
                }
                for op in operations
            ],
            "tax_results": [result.to_detailed_dict() for result in tax_results]
        }