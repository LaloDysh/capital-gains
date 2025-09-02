import sqlite3
import json
from typing import List, Optional
from decimal import Decimal
from datetime import datetime
from pathlib import Path
import os

from ...domain.entities.operation import Operation
from ...domain.entities.tax_result import TaxResult
from ...domain.entities.portfolio import Portfolio
from ...domain.ports.repository_ports import (
    OperationRepositoryPort,
    TaxResultRepositoryPort,
    PortfolioRepositoryPort
)


class SQLiteRepository(OperationRepositoryPort, TaxResultRepositoryPort, PortfolioRepositoryPort):
    """Adaptador SQLite que implementa todos los puertos de repositorio - VERSIÓN MEJORADA"""
    
    def __init__(self, db_path: str = "capital_gains.db"):
        self.db_path = self._validate_db_path(db_path)
        self._init_database()
    
    def _validate_db_path(self, db_path: str) -> str:
        """Valida y prepara la ruta de la base de datos"""
        path = Path(db_path)
        
        # Si es una ruta relativa, hacerla absoluta desde el directorio actual
        if not path.is_absolute():
            path = Path.cwd() / path
        
        # Crear el directorio padre si no existe
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            raise OSError(f"Cannot create directory {path.parent}: {e}")
        
        # Verificar permisos de escritura
        if not os.access(path.parent, os.W_OK):
            raise PermissionError(f"No write permission for directory: {path.parent}")
        
        return str(path)
    
    def _init_database(self):
        """Inicializa las tablas de la base de datos con manejo de errores"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                # Habilitar foreign keys
                conn.execute("PRAGMA foreign_keys = ON")
                
                # Crear tabla de portafolios
                conn.execute('''
                    CREATE TABLE IF NOT EXISTS portfolios (
                        portfolio_id TEXT PRIMARY KEY,
                        stocks_quantity INTEGER NOT NULL DEFAULT 0,
                        weighted_average_price REAL NOT NULL DEFAULT 0.0,
                        accumulated_losses REAL NOT NULL DEFAULT 0.0,
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL
                    )
                ''')
                
                # Crear tabla de operaciones
                conn.execute('''
                    CREATE TABLE IF NOT EXISTS operations (
                        operation_id TEXT PRIMARY KEY,
                        portfolio_id TEXT NOT NULL DEFAULT 'default',
                        operation_type TEXT NOT NULL CHECK (operation_type IN ('buy', 'sell')),
                        unit_cost REAL NOT NULL CHECK (unit_cost >= 0),
                        quantity INTEGER NOT NULL CHECK (quantity > 0),
                        timestamp TEXT NOT NULL,
                        FOREIGN KEY (portfolio_id) REFERENCES portfolios (portfolio_id) ON DELETE CASCADE
                    )
                ''')
                
                # Crear tabla de resultados de impuestos
                conn.execute('''
                    CREATE TABLE IF NOT EXISTS tax_results (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        operation_id TEXT,
                        portfolio_id TEXT NOT NULL DEFAULT 'default',
                        tax REAL NOT NULL CHECK (tax >= 0),
                        profit_before_tax REAL,
                        total_operation_amount REAL,
                        calculated_at TEXT NOT NULL,
                        FOREIGN KEY (operation_id) REFERENCES operations (operation_id) ON DELETE SET NULL,
                        FOREIGN KEY (portfolio_id) REFERENCES portfolios (portfolio_id) ON DELETE CASCADE
                    )
                ''')
                
                # Crear índices para mejor performance
                conn.execute('CREATE INDEX IF NOT EXISTS idx_operations_portfolio_id ON operations(portfolio_id)')
                conn.execute('CREATE INDEX IF NOT EXISTS idx_operations_timestamp ON operations(timestamp)')
                conn.execute('CREATE INDEX IF NOT EXISTS idx_tax_results_portfolio_id ON tax_results(portfolio_id)')
                conn.execute('CREATE INDEX IF NOT EXISTS idx_tax_results_calculated_at ON tax_results(calculated_at)')
                
                conn.commit()
                
        except sqlite3.Error as e:
            raise RuntimeError(f"Database initialization failed: {e}")
        except Exception as e:
            raise RuntimeError(f"Unexpected error during database initialization: {e}")
    
    def get_database_info(self) -> dict:
        """Obtiene información sobre la base de datos"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Obtener lista de tablas
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                tables = [table[0] for table in cursor.fetchall()]
                
                # Obtener número de registros por tabla
                table_counts = {}
                for table in tables:
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    table_counts[table] = cursor.fetchone()[0]
                
                # Obtener tamaño del archivo
                file_size = os.path.getsize(self.db_path) if os.path.exists(self.db_path) else 0
                
                return {
                    "database_path": self.db_path,
                    "file_size_bytes": file_size,
                    "tables": tables,
                    "record_counts": table_counts
                }
        except Exception as e:
            return {"error": str(e)}
    
    # OperationRepositoryPort implementation
    def save_operation(self, operation: Operation) -> None:
        """Guarda una operación en la base de datos"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute('''
                    INSERT OR REPLACE INTO operations 
                    (operation_id, portfolio_id, operation_type, unit_cost, quantity, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    operation.operation_id,
                    "default",  # Por ahora usamos un portfolio_id por defecto
                    operation.operation_type,
                    float(operation.unit_cost),
                    operation.quantity,
                    operation.timestamp.isoformat()
                ))
                conn.commit()
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to save operation: {e}")
    
    def get_operations_by_portfolio_id(self, portfolio_id: str) -> List[Operation]:
        """Obtiene todas las operaciones de un portafolio"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute('''
                    SELECT operation_id, operation_type, unit_cost, quantity, timestamp
                    FROM operations WHERE portfolio_id = ?
                    ORDER BY timestamp
                ''', (portfolio_id,))
                
                operations = []
                for row in cursor.fetchall():
                    operation = Operation(
                        operation_type=row[1],
                        unit_cost=Decimal(str(row[2])),
                        quantity=row[3],
                        timestamp=datetime.fromisoformat(row[4]),
                        operation_id=row[0]
                    )
                    operations.append(operation)
                
                return operations
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to get operations: {e}")
    
    def get_operation_by_id(self, operation_id: str) -> Optional[Operation]:
        """Obtiene una operación por su ID"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute('''
                    SELECT operation_type, unit_cost, quantity, timestamp
                    FROM operations WHERE operation_id = ?
                ''', (operation_id,))
                
                row = cursor.fetchone()
                if row:
                    return Operation(
                        operation_type=row[0],
                        unit_cost=Decimal(str(row[1])),
                        quantity=row[2],
                        timestamp=datetime.fromisoformat(row[3]),
                        operation_id=operation_id
                    )
                return None
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to get operation: {e}")
    
    # TaxResultRepositoryPort implementation
    def save_tax_result(self, tax_result: TaxResult) -> None:
        """Guarda un resultado de impuesto"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute('''
                    INSERT INTO tax_results 
                    (operation_id, portfolio_id, tax, profit_before_tax, total_operation_amount, calculated_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    tax_result.operation_id,
                    "default",  # Por ahora usamos un portfolio_id por defecto
                    float(tax_result.tax),
                    float(tax_result.profit_before_tax) if tax_result.profit_before_tax else None,
                    float(tax_result.total_operation_amount) if tax_result.total_operation_amount else None,
                    tax_result.calculated_at.isoformat()
                ))
                conn.commit()
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to save tax result: {e}")
    
    def get_tax_results_by_portfolio_id(self, portfolio_id: str) -> List[TaxResult]:
        """Obtiene todos los resultados de impuestos de un portafolio"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute('''
                    SELECT operation_id, tax, profit_before_tax, total_operation_amount, calculated_at
                    FROM tax_results WHERE portfolio_id = ?
                    ORDER BY calculated_at
                ''', (portfolio_id,))
                
                results = []
                for row in cursor.fetchall():
                    tax_result = TaxResult(
                        tax=Decimal(str(row[1])),
                        operation_id=row[0],
                        profit_before_tax=Decimal(str(row[2])) if row[2] else None,
                        total_operation_amount=Decimal(str(row[3])) if row[3] else None,
                        calculated_at=datetime.fromisoformat(row[4])
                    )
                    results.append(tax_result)
                
                return results
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to get tax results: {e}")
    
    # PortfolioRepositoryPort implementation
    def save_portfolio(self, portfolio: Portfolio) -> None:
        """Guarda un portafolio"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute('''
                    INSERT OR REPLACE INTO portfolios 
                    (portfolio_id, stocks_quantity, weighted_average_price, accumulated_losses, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    portfolio.portfolio_id,
                    portfolio.stocks_quantity,
                    float(portfolio.weighted_average_price),
                    float(portfolio.accumulated_losses),
                    portfolio.created_at.isoformat(),
                    portfolio.updated_at.isoformat()
                ))
                conn.commit()
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to save portfolio: {e}")
    
    def get_portfolio_by_id(self, portfolio_id: str) -> Optional[Portfolio]:
        """Obtiene un portafolio por su ID"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute('''
                    SELECT stocks_quantity, weighted_average_price, accumulated_losses, created_at, updated_at
                    FROM portfolios WHERE portfolio_id = ?
                ''', (portfolio_id,))
                
                row = cursor.fetchone()
                if row:
                    portfolio_data = {
                        "portfolio_id": portfolio_id,
                        "stocks_quantity": row[0],
                        "weighted_average_price": row[1],
                        "accumulated_losses": row[2],
                        "created_at": row[3],
                        "updated_at": row[4]
                    }
                    return Portfolio.from_dict(portfolio_data)
                return None
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to get portfolio: {e}")
    
    def delete_portfolio(self, portfolio_id: str) -> None:
        """Elimina un portafolio y sus datos relacionados"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                # Las foreign keys con CASCADE se encargan de la limpieza
                conn.execute('DELETE FROM portfolios WHERE portfolio_id = ?', (portfolio_id,))
                conn.commit()
        except sqlite3.Error as e:
            raise RuntimeError(f"Failed to delete portfolio: {e}")