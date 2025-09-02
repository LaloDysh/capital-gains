import sys
import os
import sqlite3
from pathlib import Path

# Agregar src al path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.infrastructure.adapters.sqlite_repository import SQLiteRepository


def validate_db_path(db_path: str) -> str:
    """Valida y prepara la ruta de la base de datos"""
    # Convertir a Path object para mejor manejo
    path = Path(db_path)
    
    # Si es una ruta relativa, hacerla absoluta desde el directorio actual
    if not path.is_absolute():
        path = Path.cwd() / path
    
    # Crear el directorio padre si no existe
    path.parent.mkdir(parents=True, exist_ok=True)
    
    # Verificar que podemos escribir en el directorio
    if not os.access(path.parent, os.W_OK):
        raise PermissionError(f"No write permission for directory: {path.parent}")
    
    return str(path)


def test_database_connection(db_path: str) -> bool:
    """Prueba la conexión a la base de datos"""
    try:
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            return True
    except Exception as e:
        print(f"Database connection test failed: {e}")
        return False


def setup_database(db_path: str = "capital_gains.db"):
    """Configura la base de datos inicial con manejo robusto de errores"""
    try:
        print(f"Setting up database at: {db_path}")
        
        # Validar y preparar la ruta
        validated_path = validate_db_path(db_path)
        print(f"Validated path: {validated_path}")
        
        # Verificar si el archivo ya existe
        if os.path.exists(validated_path):
            response = input(f"Database file already exists at {validated_path}. Overwrite? (y/N): ")
            if response.lower() != 'y':
                print("Setup cancelled.")
                return
            
            # Hacer backup del archivo existente
            backup_path = f"{validated_path}.backup"
            try:
                os.rename(validated_path, backup_path)
                print(f"Existing database backed up to: {backup_path}")
            except Exception as e:
                print(f"Warning: Could not backup existing database: {e}")
        
        # Crear repositorio (esto inicializa las tablas)
        print("Creating database tables...")
        repository = SQLiteRepository(validated_path)
        
        # Verificar que la base de datos se creó correctamente
        if test_database_connection(validated_path):
            print("✅ Database setup completed successfully!")
            print(f"📁 Database file created: {validated_path}")
            
            # Mostrar información de las tablas creadas
            with sqlite3.connect(validated_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                tables = cursor.fetchall()
                print(f"📊 Tables created: {', '.join([table[0] for table in tables])}")
        else:
            print("❌ Database setup failed!")
            sys.exit(1)
            
    except PermissionError as e:
        print(f"❌ Permission error: {e}")
        print("💡 Try running with appropriate permissions or choose a different path.")
        sys.exit(1)
    except FileNotFoundError as e:
        print(f"❌ Path error: {e}")
        print("💡 Make sure the directory exists or can be created.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error during database setup: {e}")
        print("💡 Check the error message above for details.")
        sys.exit(1)

def show_usage():
    """Muestra información de uso del script"""
    print("""
Usage: python scripts/setup_db.py [database_path]

Arguments:
  database_path    Path where to create the database file (default: capital_gains.db)

Examples:
  python scripts/setup_db.py                           # Creates capital_gains.db in current directory
  python scripts/setup_db.py my_database.db           # Creates my_database.db in current directory
  python scripts/setup_db.py /tmp/capital_gains.db    # Creates database in /tmp directory
  python scripts/setup_db.py ./data/capital_gains.db  # Creates database in ./data directory

Note: The script will create the directory structure if it doesn't exist.
    """)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] in ["-h", "--help"]:
            show_usage()
            sys.exit(0)
        db_path = sys.argv[1]
    else:
        db_path = "capital_gains.db"
    
    setup_database(db_path)