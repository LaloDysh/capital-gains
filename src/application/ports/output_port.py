from abc import ABC, abstractmethod
from typing import List
from ...domain.entities.tax_result import TaxResult


class OutputPort(ABC):
    """Puerto de salida - Define cómo se escriben los resultados"""
    
    @abstractmethod
    def write_results(self, results: List[List[TaxResult]]) -> None:
        pass