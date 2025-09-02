import json
from typing import List
from datetime import datetime

from ...application.ports.output_port import OutputPort
from ...domain.entities.tax_result import TaxResult


class JsonFileOutputAdapter(OutputPort):
    """Adaptador para escribir resultados a archivo JSON"""
    
    def __init__(self, file_path: str = None):
        self.file_path = file_path or f"tax_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    def write_results(self, results: List[List[TaxResult]]) -> None:
        """Escribe resultados a archivo JSON"""
        output_data = {
            "timestamp": datetime.now().isoformat(),
            "results": []
        }
        
        for batch_results in results:
            batch_data = [result.to_detailed_dict() for result in batch_results]
            output_data["results"].append(batch_data)
        
        with open(self.file_path, 'w') as file:
            json.dump(output_data, file, indent=2)
        
        print(f"Results saved to {self.file_path}")