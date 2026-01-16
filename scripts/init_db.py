"""
Script to initialize PostgreSQL database with schema
"""
import sys
import logging
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent / 'backend'
sys.path.insert(0, str(backend_path))

from database import db

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def init_database():
    """Initialize database with schema"""
    try:
        schema_file = backend_path / 'schema.sql'
        
        if not schema_file.exists():
            logger.error(f"Schema file not found: {schema_file}")
            return False
        
        logger.info("Initializing database schema...")
        db.execute_schema(str(schema_file))
        logger.info("✅ Database initialized successfully!")
        
        # Verify tables were created
        with db.get_cursor() as cursor:
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
                ORDER BY table_name
            """)
            tables = [row['table_name'] for row in cursor.fetchall()]
        
        logger.info(f"Created tables: {', '.join(tables)}")
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to initialize database: {e}")
        return False
    finally:
        db.close()


if __name__ == '__main__':
    success = init_database()
    sys.exit(0 if success else 1)
