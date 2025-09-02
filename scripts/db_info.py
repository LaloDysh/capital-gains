
import sys
import json
from pathlib import Path

# Agregar src al path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.infrastructure.adapters.sqlite_repository import SQLiteRepository


def show_database_info(db_path: str = "capital_gains.db"):
    """Muestra información detallada de la base de datos"""
    try:
        repository = SQLiteRepository(db_path)
        info = repository.get_database_info()
        
        if "error" in info:
            print(f"❌ Error accessing database: {info['error']}")
            return
        
        print("📊 Database Information")
        print("=" * 50)
        print(f"📁 Path: {info['database_path']}")
        print(f"💾 Size: {info['file_size_bytes']:,} bytes")
        print(f"🗂️  Tables: {', '.join(info['tables'])}")
        print("\n📈 Record Counts:")
        for table, count in info['record_counts'].items():
            print(f"  • {table}: {count:,} records")
        
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    db_path = sys.argv[1] if len(sys.argv) > 1 else "capital_gains.db"
    show_database_info(db_path)