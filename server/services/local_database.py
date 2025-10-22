import sqlite3
import os
from contextlib import contextmanager
import logging

logger = logging.getLogger(__name__)

class LocalDatabase:
    def __init__(self, db_path="wildlife_local.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize local SQLite database with required tables"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Create users table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        id TEXT PRIMARY KEY,
                        email TEXT NOT NULL UNIQUE,
                        full_name TEXT,
                        role TEXT NOT NULL DEFAULT 'ranger',
                        department TEXT,
                        phone TEXT,
                        is_active BOOLEAN DEFAULT 1,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Create wildlife_detections table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS wildlife_detections (
                        id TEXT PRIMARY KEY,
                        user_id TEXT,
                        species TEXT NOT NULL,
                        behavior TEXT NOT NULL,
                        confidence REAL NOT NULL,
                        location TEXT NOT NULL,
                        coordinates TEXT NOT NULL,
                        risk_level TEXT NOT NULL,
                        sensor_id TEXT NOT NULL,
                        audio_signature TEXT,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        weather_conditions TEXT,
                        response_team TEXT,
                        estimated_response_time TEXT,
                        status TEXT NOT NULL DEFAULT 'detected',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (user_id) REFERENCES users (id)
                    )
                """)
                
                # Create alerts table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS alerts (
                        id TEXT PRIMARY KEY,
                        detection_id TEXT,
                        animal TEXT NOT NULL,
                        location TEXT NOT NULL,
                        risk_level TEXT NOT NULL,
                        status TEXT NOT NULL DEFAULT 'Active',
                        response_time TEXT,
                        description TEXT NOT NULL,
                        actions TEXT DEFAULT '[]',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        resolved_at TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (detection_id) REFERENCES wildlife_detections (id)
                    )
                """)
                
                # Create user_sessions table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS user_sessions (
                        id TEXT PRIMARY KEY,
                        user_id TEXT NOT NULL,
                        token_jti TEXT NOT NULL UNIQUE,
                        expires_at TIMESTAMP NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
                    )
                """)
                
                conn.commit()
                logger.info("✅ Local SQLite database initialized successfully")
                
        except Exception as e:
            logger.error(f"Failed to initialize local database: {e}")
            raise
    
    @contextmanager
    def get_connection(self):
        """Get database connection with proper cleanup"""
        conn = None
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row  # This allows dict-like access to rows
            yield conn
        except Exception as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if conn:
                conn.close()
    
    def execute_query(self, query, params=None, fetch=False):
        """Execute a query and return results"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            try:
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                
                if fetch:
                    if fetch == 'one':
                        row = cursor.fetchone()
                        return dict(row) if row else None
                    else:
                        rows = cursor.fetchall()
                        return [dict(row) for row in rows]
                
                conn.commit()
                
                # For INSERT operations, return the number of rows affected
                # For SQLite, we can also get the last row ID if needed
                if query.strip().upper().startswith('INSERT'):
                    return cursor.rowcount if cursor.rowcount > 0 else 1  # Return 1 for successful insert
                
                return cursor.rowcount
                
            except Exception as e:
                logger.error(f"SQLite query error: {e}")
                logger.error(f"Query: {query}")
                logger.error(f"Params: {params}")
                raise

# Create global instance
local_db = LocalDatabase()