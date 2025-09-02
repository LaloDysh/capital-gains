import json
from decimal import Decimal
from typing import List
import uuid

from ...application.ports.input_port import InputPort
from ...domain.entities.operation import Operation


class FileInputAdapter(InputPort):
    """Adaptador para leer desde archivo"""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
    
    def read_operations(self) -> List[List[Operation]]:
        operations_batches = []
        
        with open(self.file_path, 'r') as file:
            for line in file:
                line = line.strip()
                if not line:
                    continue
                
                operations_data = json.loads(line)
                operations = []
                
                for op_data in operations_data:
                    operation = Operation(
                        operation_type=op_data["operation"],
                        unit_cost=Decimal(str(op_data["unit-cost"])),
                        quantity=int(op_data["quantity"]),
                        operation_id=str(uuid.uuid4())
                    )
                    operations.append(operation)
                
                operations_batches.append(operations)
        
        return operations_batches