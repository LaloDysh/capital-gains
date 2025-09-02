import json
from decimal import Decimal
from typing import List
import uuid

from ...application.ports.input_port import InputPort
from ...domain.entities.operation import Operation


class StdinInputAdapter(InputPort):
    """Adaptador para leer desde stdin"""
    
    def read_operations(self) -> List[List[Operation]]:
        """Lee operaciones desde stdin hasta encontrar una línea vacía"""
        operations_batches = []
        
        try:
            while True:
                line = input().strip()
                if not line:
                    break
                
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
                
        except EOFError:
            # Fin de entrada estándar
            pass
        
        return operations_batches