from abc import ABC, abstractmethod
from typing import List, Optional
from ..entities.operation import Operation
from ..entities.tax_result import TaxResult
from ..entities.portfolio import Portfolio


class OperationRepositoryPort(ABC):
    """Puerto para persistencia de operaciones"""
    
    @abstractmethod
    def save_operation(self, operation: Operation) -> None:
        pass
    
    @abstractmethod
    def get_operations_by_portfolio_id(self, portfolio_id: str) -> List[Operation]:
        pass
    
    @abstractmethod
    def get_operation_by_id(self, operation_id: str) -> Optional[Operation]:
        pass


class TaxResultRepositoryPort(ABC):
    """Puerto para persistencia de resultados de impuestos"""
    
    @abstractmethod
    def save_tax_result(self, tax_result: TaxResult) -> None:
        pass
    
    @abstractmethod
    def get_tax_results_by_portfolio_id(self, portfolio_id: str) -> List[TaxResult]:
        pass


class PortfolioRepositoryPort(ABC):
    """Puerto para persistencia de portafolios"""
    
    @abstractmethod
    def save_portfolio(self, portfolio: Portfolio) -> None:
        pass
    
    @abstractmethod
    def get_portfolio_by_id(self, portfolio_id: str) -> Optional[Portfolio]:
        pass
    
    @abstractmethod
    def delete_portfolio(self, portfolio_id: str) -> None:
        pass