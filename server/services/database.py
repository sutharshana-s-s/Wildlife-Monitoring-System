import psycopg2
import psycopg2.extras
from psycopg2.pool import ThreadedConnectionPool
import os
from dotenv import load_dotenv
import uuid
import json

load_dotenv()

class Database:
    def __init__(self):
        self.database_url = os.getenv('DATABASE_URL')
        self.use_local = False
        
        if not self.database_url:
            print("⚠️ DATABASE_URL not found, switching to local SQLite database")
            self.use_local = True
            self._init_local_db()
            return
        
        try:
            # Create connection pool for better performance
            self.pool = ThreadedConnectionPool(
                minconn=1,
                maxconn=10,
                dsn=self.database_url
            )
            print("✅ Connected to Supabase PostgreSQL database")
        except Exception as e:
            print(f"⚠️ Failed to connect to Supabase database: {e}")
            print("⚠️ Switching to local SQLite database")
            self.use_local = True
            self._init_local_db()
    
    def _init_local_db(self):
        """Initialize local SQLite database as fallback"""
        try:
            from services.local_database import local_db
            self.local_db = local_db
            print("✅ Local SQLite database initialized as fallback")
        except Exception as e:
            print(f"❌ Failed to initialize local database: {e}")
            raise
    
    def get_connection(self):
        if self.use_local:
            raise NotImplementedError("Use execute_query for local database")
        return self.pool.getconn()
    
    def put_connection(self, conn):
        if not self.use_local:
            self.pool.putconn(conn)
    
    def execute_query(self, query, params=None, fetch=False):
        if self.use_local:
            # Convert PostgreSQL-style queries to SQLite-compatible ones
            sqlite_query = self._convert_to_sqlite(query)
            sqlite_params = self._convert_params(params)
            return self.local_db.execute_query(sqlite_query, sqlite_params, fetch)
        
        # Original PostgreSQL implementation
        conn = None
        try:
            conn = self.get_connection()
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cursor:
                cursor.execute(query, params)
                if fetch:
                    if fetch == 'one':
                        return cursor.fetchone()
                    else:
                        return cursor.fetchall()
                conn.commit()
                return cursor.rowcount
        except Exception as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if conn:
                self.put_connection(conn)
    
    def _convert_to_sqlite(self, query):
        """Convert PostgreSQL-specific query syntax to SQLite"""
        # Convert parameter placeholders from %s to ?
        import re
        
        # Count the number of %s placeholders
        placeholder_count = query.count('%s')
        
        # Replace all %s with ?
        query = query.replace('%s', '?')
        
        # Convert RETURNING clauses
        query = query.replace("RETURNING id", "")
        
        # Convert UUID generation
        query = query.replace("gen_random_uuid()", "'{}'".format(str(uuid.uuid4())))
        
        # Convert JSONB to TEXT
        query = query.replace("JSONB", "TEXT")
        
        # Convert timestamp with timezone
        query = query.replace("TIMESTAMP WITH TIME ZONE", "TIMESTAMP")
        query = query.replace("now()", "CURRENT_TIMESTAMP")
        
        # Convert NUMERIC to REAL
        query = query.replace("NUMERIC", "REAL")
        
        # Convert CHECK constraints (SQLite has limited support)
        query = re.sub(r'CHECK \([^)]+\)', '', query)
        
        # Convert REFERENCES with ON DELETE CASCADE
        query = query.replace("ON DELETE CASCADE", "")
        
        return query
    
    def _convert_params(self, params):
        """Convert parameters for SQLite"""
        if not params:
            return params
        
        converted = []
        for param in params:
            if isinstance(param, dict):
                # Convert dict to JSON string for SQLite
                converted.append(json.dumps(param))
            elif isinstance(param, list):
                # Convert list to JSON string for SQLite
                converted.append(json.dumps(param))
            else:
                converted.append(param)
        return converted
    
    def create_tables(self):
        """Create necessary tables for the wildlife monitoring system"""
        
        # Note: These tables should already exist in Supabase
        # This method will only create them if they don't exist
        
        create_users_table = """
        CREATE TABLE IF NOT EXISTS users (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            email TEXT NOT NULL UNIQUE,
            full_name TEXT,
            role TEXT NOT NULL DEFAULT 'ranger' CHECK (role = ANY (ARRAY['admin', 'ranger', 'researcher', 'viewer'])),
            department TEXT,
            phone TEXT,
            is_active BOOLEAN DEFAULT true,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT now(),
            updated_at TIMESTAMP WITH TIME ZONE DEFAULT now()
        );
        """
        
        create_audio_files_table = """
        CREATE TABLE IF NOT EXISTS audio_files (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            filename TEXT NOT NULL,
            file_path TEXT NOT NULL UNIQUE,
            file_size BIGINT NOT NULL,
            mime_type TEXT NOT NULL,
            uploaded_at TIMESTAMP WITH TIME ZONE DEFAULT now(),
            uploaded_by TEXT NOT NULL,
            location TEXT,
            coordinates JSONB,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT now(),
            updated_at TIMESTAMP WITH TIME ZONE DEFAULT now()
        );
        """
        
        create_audio_classifications_table = """
        CREATE TABLE IF NOT EXISTS audio_classifications (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            audio_file_id UUID REFERENCES audio_files(id),
            species TEXT NOT NULL,
            confidence NUMERIC NOT NULL CHECK (confidence >= 0 AND confidence <= 100),
            behavior TEXT NOT NULL,
            emotion TEXT NOT NULL,
            location TEXT NOT NULL,
            audio_features JSONB NOT NULL,
            processed_at TIMESTAMP WITH TIME ZONE DEFAULT now(),
            status TEXT NOT NULL DEFAULT 'processing' CHECK (status = ANY (ARRAY['processing', 'completed', 'failed'])),
            created_at TIMESTAMP WITH TIME ZONE DEFAULT now(),
            updated_at TIMESTAMP WITH TIME ZONE DEFAULT now()
        );
        """
        
        create_wildlife_detections_table = """
        CREATE TABLE IF NOT EXISTS wildlife_detections (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            user_id UUID REFERENCES users(id),
            species TEXT NOT NULL,
            behavior TEXT NOT NULL,
            confidence NUMERIC NOT NULL CHECK (confidence >= 0 AND confidence <= 100),
            location TEXT NOT NULL,
            coordinates JSONB NOT NULL,
            risk_level TEXT NOT NULL CHECK (risk_level = ANY (ARRAY['Low', 'Medium', 'High', 'Critical'])),
            sensor_id TEXT NOT NULL,
            audio_signature TEXT,
            timestamp TIMESTAMP WITH TIME ZONE DEFAULT now(),
            weather_conditions JSONB,
            response_team TEXT,
            estimated_response_time TEXT,
            status TEXT NOT NULL DEFAULT 'detected' CHECK (status = ANY (ARRAY['detected', 'investigating', 'resolved'])),
            created_at TIMESTAMP WITH TIME ZONE DEFAULT now(),
            updated_at TIMESTAMP WITH TIME ZONE DEFAULT now()
        );
        """
        
        create_user_sessions_table = """
        CREATE TABLE IF NOT EXISTS user_sessions (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            user_id UUID REFERENCES users(id) ON DELETE CASCADE,
            token_jti TEXT NOT NULL UNIQUE,
            expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT now()
        );
        """
        
        create_alerts_table = """
        CREATE TABLE IF NOT EXISTS alerts (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            detection_id UUID REFERENCES wildlife_detections(id),
            animal TEXT NOT NULL,
            location TEXT NOT NULL,
            risk_level TEXT NOT NULL CHECK (risk_level = ANY (ARRAY['Low', 'Medium', 'High', 'Critical'])),
            status TEXT NOT NULL DEFAULT 'Active' CHECK (status = ANY (ARRAY['Active', 'Resolved', 'Pending'])),
            response_time TEXT,
            description TEXT NOT NULL,
            actions TEXT[] DEFAULT '{}',
            created_at TIMESTAMP WITH TIME ZONE DEFAULT now(),
            resolved_at TIMESTAMP WITH TIME ZONE,
            updated_at TIMESTAMP WITH TIME ZONE DEFAULT now()
        );
        """
        
        # Create indexes for better performance
        create_indexes = [
            "CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);",
            "CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);",
            "CREATE INDEX IF NOT EXISTS idx_user_sessions_token_jti ON user_sessions(token_jti);",
            "CREATE INDEX IF NOT EXISTS idx_user_sessions_expires_at ON user_sessions(expires_at);",
            "CREATE INDEX IF NOT EXISTS idx_audio_files_uploaded_by ON audio_files(uploaded_by);",
            "CREATE INDEX IF NOT EXISTS idx_audio_files_created_at ON audio_files(created_at);",
            "CREATE INDEX IF NOT EXISTS idx_audio_classifications_species ON audio_classifications(species);",
            "CREATE INDEX IF NOT EXISTS idx_audio_classifications_status ON audio_classifications(status);",
            "CREATE INDEX IF NOT EXISTS idx_wildlife_detections_species ON wildlife_detections(species);",
            "CREATE INDEX IF NOT EXISTS idx_wildlife_detections_user_id ON wildlife_detections(user_id);",
            "CREATE INDEX IF NOT EXISTS idx_wildlife_detections_risk_level ON wildlife_detections(risk_level);",
            "CREATE INDEX IF NOT EXISTS idx_wildlife_detections_status ON wildlife_detections(status);",
            "CREATE INDEX IF NOT EXISTS idx_wildlife_detections_timestamp ON wildlife_detections(timestamp);",
            "CREATE INDEX IF NOT EXISTS idx_alerts_status ON alerts(status);",
            "CREATE INDEX IF NOT EXISTS idx_alerts_risk_level ON alerts(risk_level);",
            "CREATE INDEX IF NOT EXISTS idx_alerts_created_at ON alerts(created_at);"
        ]
        
        try:
            # Create tables (they should already exist in Supabase)
            self.execute_query(create_users_table)
            self.execute_query(create_audio_files_table)
            self.execute_query(create_audio_classifications_table)
            self.execute_query(create_wildlife_detections_table)
            self.execute_query(create_user_sessions_table)
            self.execute_query(create_alerts_table)
            
            # Create indexes
            for index_query in create_indexes:
                self.execute_query(index_query)
                
            print("✅ Database tables synchronized successfully")
            
        except Exception as e:
            print(f"❌ Error synchronizing database tables: {e}")
            print("ℹ️  Note: Tables may already exist in Supabase, which is expected")
            # Don't raise the error since tables likely already exist

# Initialize database instance
db = Database()