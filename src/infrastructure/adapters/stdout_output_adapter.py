import json
from typing import List

from ...application.ports.output_port import OutputPort
from ...domain.entities.tax_result import TaxResult


class StdoutOutputAdapter(OutputPort):
    """Adaptador para escribir a stdout"""
    
    def write_results(self, results: List[List[TaxResult]]) -> None:
        """Escribe resultados a stdout en formato JSON"""
        for batch_results in results:
            result_dicts = [result.to_dict() for result in batch_results]
            print(json.dumps(result_dicts))