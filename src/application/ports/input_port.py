from abc import ABC, abstractmethod
from typing import List
from ...domain.entities.operation import Operation


class InputPort(ABC):
    """Puerto de entrada - Define cómo se leen las operaciones"""
    
    @abstractmethod
    def read_operations(self) -> List[List[Operation]]:
        pass