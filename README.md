# Capital Gains Calculator

Una aplicación CLI que calcula impuestos sobre ganancias de capital en operaciones de compra/venta de acciones, implementada con **Arquitectura Hexagonal** y persistencia en base de datos.

## 🏗️ Arquitectura

Este proyecto implementa **Arquitectura Hexagonal (Ports and Adapters)** para lograr:

- **Separación de responsabilidades**: El dominio está completamente aislado de detalles de infraestructura
- **Testabilidad**: Testing unitario e integración con 100% de éxito (15/15 tests)
- **Extensibilidad**: Nuevos adaptadores pueden agregarse sin cambiar la lógica de negocio
- **Mantenibilidad**: Cambios en UI, DB o servicios externos no afectan el core

### Capas de la Arquitectura

```
src/
├── domain/                    # Núcleo del negocio
│   ├── entities/             # Operation, Portfolio, TaxResult
│   ├── services/             # TaxCalculator, CapitalGainsService
│   └── ports/                # Interfaces del dominio
├── application/              # Casos de uso
│   ├── ports/                # InputPort, OutputPort
│   └── use_cases/            # CalculateCapitalGains
└── infrastructure/           # Adaptadores
    └── adapters/             # Stdin, Stdout, SQLite, File
```

## 🚀 Quick Start

# Crear y activar virtual environment
python3 -m venv venv
source venv/bin/activate  
# En Windows: 
venv\Scripts\activate

# Instalar dependencias
pip install pytest pytest-cov black flake8 mypy

# Configurar estructura
mkdir -p tests/unit tests/integration
find src tests -type d -exec touch {}/__init__.py \;
export PYTHONPATH="${PWD}:${PYTHONPATH}"
```

### Uso Básico
```bash
# Ejecutar aplicación
python main.py < examples/input_case1.txt

# Con redirección de entrada
echo '[{"operation":"buy", "unit-cost":10.00, "quantity": 100}]' | python main.py

# Con persistencia en base de datos
python scripts/setup_db.py
python main_with_persistence.py < examples/input_case1.txt
```

## 📊 Testing

### Ejecutar Tests
```bash
# Todos los tests (15 tests)
PYTHONPATH=. python3 -m pytest tests/ -v

# Tests unitarios únicamente
PYTHONPATH=. python3 -m pytest tests/unit/ -v

# Tests de integración únicamente  
PYTHONPATH=. python3 -m pytest tests/integration/ -v

# Con reporte de cobertura
PYTHONPATH=. python3 -m pytest tests/ --cov=src --cov-report=html
# En macOS
open htmlcov/index.html  

```


### Cobertura de Tests
- **15/15 tests PASSED** ✅
- **Coverage actual: 29%** (core business logic cubierto)
- Tests incluyen todos los casos de ejemplo de Nubank
- Case #9 específicamente testeado y funcionando

### Estructura de Tests
```
tests/
├── unit/
│   ├── test_entities.py      # Operation, Portfolio, TaxResult
│   └── test_services.py      # TaxCalculator, CapitalGainsService
├── integration/
│   └── test_use_cases.py     # Casos de Nubank (1, 2, 9)
└── test_simple.py            # Tests básicos de verificación
```

## 💾 Base de Datos y Persistencia

### Configuración de Base de Datos
```bash
# Configurar SQLite database
python scripts/setup_db.py

# Configurar en ubicación específica
python scripts/setup_db.py ./data/capital_gains.db

# Ver información de la base de datos
python scripts/db_info.py
```

### Uso con Persistencia
```bash
# Ejecutar con persistencia
python main_with_persistence.py < examples/input_case1.txt

# Ver historial de transacciones
python main_with_persistence.py --history

# Exportar datos del portafolio
python scripts/export_portfolio.py default portfolio_data.json
```

## 📋 Casos de Ejemplo

### Casos de Nubank Incluidos
```bash
# Case #1: Operaciones por debajo del umbral
python main.py < examples/input_case1.txt
# Expected: [{"tax": 0.0}, {"tax": 0.0}, {"tax": 0.0}]

# Case #2: Ganancia y pérdida
python main.py < examples/input_case2.txt  
# Expected: [{"tax": 0.0}, {"tax": 10000.0}, {"tax": 0.0}]

# Case #9: Caso complejo con múltiples operaciones
echo '[{"operation":"buy", "unit-cost": 5000.00, "quantity": 10},{"operation":"sell", "unit-cost": 4000.00, "quantity": 5},{"operation":"buy", "unit-cost": 15000.00, "quantity": 5},{"operation":"buy", "unit-cost": 4000.00, "quantity": 2},{"operation":"buy", "unit-cost": 23000.00, "quantity": 2},{"operation":"sell", "unit-cost": 20000.00, "quantity": 1},{"operation":"sell", "unit-cost": 12000.00, "quantity": 10},{"operation":"sell", "unit-cost": 15000.00, "quantity": 3}]' | python main.py
# Expected: [{"tax": 0.0}, {"tax": 0.0}, {"tax": 0.0}, {"tax": 0.0}, {"tax": 0.0}, {"tax": 0.0}, {"tax": 1000.0}, {"tax": 2400.0}]
```

### Formato de Entrada
```json
[{"operation":"buy", "unit-cost":10.00, "quantity": 100}]
[{"operation":"sell", "unit-cost":15.00, "quantity": 50}]

```
**Importante**: Terminar con una línea vacía.

## 🔧 Desarrollo

### Configuración del Entorno
```bash
# Activar entorno virtual (siempre requerido)
source venv/bin/activate

# Configurar PYTHONPATH (requerido para imports)
export PYTHONPATH="${PWD}:${PYTHONPATH}"

# Verificar configuración
python -c "from src.domain.entities.operation import Operation; print('✅ Imports OK')"
```

### Comandos de Desarrollo
```bash
# Formatear código
black src/ tests/

# Verificar estilo de código
flake8 src/ tests/

# Verificar tipos
mypy src/

# Limpiar archivos temporales
find . -name "*.pyc" -delete
find . -name "__pycache__" -delete
```

### Scripts Útiles
```bash
# Ver estructura del proyecto
find src tests -name "*.py" | head -20

# Verificar que todos los módulos se importan
python -c "
import sys
sys.path.insert(0, '.')
from src.domain.entities.operation import Operation
from src.domain.services.capital_gains_service import CapitalGainsService
print('✅ All imports successful')
"
```

## 🏛️ Principios de Diseño

### Principios SOLID Implementados

#### Single Responsibility Principle (SRP)
- `Portfolio`: Solo maneja estado del portafolio
- `TaxCalculator`: Solo calcula impuestos
- `Operation`: Solo representa una operación

#### Open/Closed Principle (OCP)
- Extensible mediante nuevos adaptadores
- Agregar nuevos tipos de entrada/salida sin modificar código existente

#### Liskov Substitution Principle (LSP)
- Todos los adaptadores son intercambiables
- Implementaciones de ports mantienen contratos

#### Interface Segregation Principle (ISP)
- Interfaces pequeñas y específicas (`InputPort`, `OutputPort`)
- Clientes no dependen de métodos no utilizados

#### Dependency Inversion Principle (DIP)
- Dominio no depende de infraestructura
- Dependencias apuntan hacia abstracciones

### Patrones Implementados
- **Repository Pattern**: Persistencia abstracta
- **Strategy Pattern**: Adaptadores intercambiables  
- **Command Pattern**: Operaciones como objetos
- **Aggregate Root**: Portfolio como entidad principal

## 📈 Reglas de Negocio

### Cálculo de Impuestos
- **Tasa fija**: 20% sobre ganancias netas
- **Umbral de exención**: $20,000.00 por operación
- **Manejo de pérdidas**: Se acumulan y compensan ganancias futuras
- **Precio promedio ponderado**: Recalculado en cada compra

### Reglas Específicas
1. **Compras**: No generan impuestos
2. **Ventas ≤ $20,000**: No generan impuestos, pero pérdidas se acumulan
3. **Ventas > $20,000**: Sujetas a impuestos después de compensar pérdidas
4. **Pérdidas**: Siempre se acumulan, independiente del monto de operación

## 🚀 Extensibilidad Futura

La arquitectura permite fácilmente:

### Nuevos Adaptadores
```python
# API REST
class FastAPIAdapter(InputPort):
    def read_operations(self): ...

# Base de datos
class PostgreSQLRepository(OperationRepositoryPort): 
    def save_operation(self, operation): ...

# Messaging
class RabbitMQInputAdapter(InputPort):
    def read_operations(self): ...
```

### Nuevos Casos de Uso
```python
# Reportes
class GenerateReportsUseCase:
    def generate_monthly_report(self): ...

# Proyecciones
class CalculateTaxProjectionsUseCase:
    def project_next_quarter(self): ...
```

## 📝 Decisiones Técnicas

### ¿Por qué Arquitectura Hexagonal?
1. **Testabilidad**: Core de negocio 100% testeable sin infraestructura
2. **Flexibilidad**: Cambiar UI (web, API) sin afectar business logic
3. **Mantenibilidad**: Cambios en una capa no se propagan
4. **Extensibilidad**: Nuevos features no rompen funcionalidad existente

### ¿Por qué Decimal en lugar de float?
- **Precisión exacta** para cálculos monetarios
- **Evita errores** de redondeo de punto flotante
- **Cumple requisitos** del dominio financiero

### ¿Por qué separar clases en archivos individuales?
- **Mantenibilidad**: Fácil encontrar y modificar clases específicas
- **Testing**: Tests más enfocados y rápidos
- **Colaboración**: Sin conflictos de merge entre desarrolladores
- **Principio de Responsabilidad Única**: Un archivo, una responsabilidad

## 📄 Licencia

Este proyecto fue desarrollado como parte del challenge técnico de Nubank.

---

## 🛠️ Troubleshooting

### Problemas Comunes

#### Error: "No module named 'src'"
```bash
# Solución: Configurar PYTHONPATH
export PYTHONPATH="${PWD}:${PYTHONPATH}"
```

#### Tests no se ejecutan
```bash
# Verificar estructura
find src tests -name "*.py" | head -10

# Verificar __init__.py files
find src tests -name "__init__.py"

# Si faltan, crear:
find src tests -type d -exec touch {}/__init__.py \;
```

#### Base de datos no se crea
```bash
# Verificar permisos
ls -la capital_gains.db

# Recrear base de datos
rm -f capital_gains.db
python scripts/setup_db.py
```

### Comandos de Verificación
```bash
# Verificar que todo funciona
source venv/bin/activate
export PYTHONPATH="${PWD}:${PYTHONPATH}"
PYTHONPATH=. python3 -m pytest tests/test_simple.py -v
```