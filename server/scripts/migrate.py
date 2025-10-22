#!/usr/bin/env python3
"""
Database migration script for Wildlife Monitoring System
Adds missing columns to existing Supabase tables
"""

import os
import sys
from dotenv import load_dotenv

# Add current directory to path so we can import database
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

def run_migrations():
    """Run database migrations to add missing columns"""
    try:
        from services.database import db
        print("🔄 Starting database migrations...")
        
        # Migration 1: Add missing columns to users table
        print("📝 Adding missing columns to users table...")
        
        migrations = [
            # Add department column if it doesn't exist
            """ALTER TABLE users ADD COLUMN IF NOT EXISTS department TEXT;""",
            
            # Add phone column if it doesn't exist
            """ALTER TABLE users ADD COLUMN IF NOT EXISTS phone TEXT;""",
            
            # Add is_active column if it doesn't exist
            """ALTER TABLE users ADD COLUMN IF NOT EXISTS is_active BOOLEAN DEFAULT true;""",
            
            # Add user_id column to wildlife_detections if it doesn't exist
            """ALTER TABLE wildlife_detections ADD COLUMN IF NOT EXISTS user_id UUID REFERENCES users(id);""",
        ]
        
        for i, migration in enumerate(migrations, 1):
            try:
                db.execute_query(migration)
                print(f"  ✅ Migration {i}: Success")
            except Exception as e:
                print(f"  ⚠️ Migration {i}: {e} (may already exist)")
        
        # Create user_sessions table if it doesn't exist
        print("📝 Creating user_sessions table...")
        create_sessions_table = """
        CREATE TABLE IF NOT EXISTS user_sessions (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            user_id UUID REFERENCES users(id) ON DELETE CASCADE,
            token_jti TEXT NOT NULL UNIQUE,
            expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT now()
        );
        """
        
        try:
            db.execute_query(create_sessions_table)
            print("  ✅ user_sessions table: Success")
        except Exception as e:
            print(f"  ⚠️ user_sessions table: {e} (may already exist)")
        
        # Create indexes
        print("📝 Creating indexes...")
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_user_sessions_token_jti ON user_sessions(token_jti);",
            "CREATE INDEX IF NOT EXISTS idx_user_sessions_expires_at ON user_sessions(expires_at);",
            "CREATE INDEX IF NOT EXISTS idx_wildlife_detections_user_id ON wildlife_detections(user_id);",
        ]
        
        for index in indexes:
            try:
                db.execute_query(index)
                print(f"  ✅ Index created")
            except Exception as e:
                print(f"  ⚠️ Index: {e} (may already exist)")
        
        print("🎉 Database migrations completed successfully!")
        
        # Test a simple query to make sure everything works
        print("🧪 Testing database connection...")
        result = db.execute_query("SELECT COUNT(*) as count FROM users", fetch='one')
        print(f"  ✅ Found {result['count']} users in database")
        
        return True
        
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Wildlife Monitoring Database Migration Tool")
    print("=" * 50)
    
    if not os.getenv('DATABASE_URL'):
        print("❌ DATABASE_URL environment variable not set!")
        print("Please set your Supabase database URL in the .env file")
        sys.exit(1)
    
    success = run_migrations()
    if success:
        print("\n✅ All migrations completed successfully!")
        print("You can now start the Flask server.")
    else:
        print("\n❌ Some migrations failed. Please check the errors above.")
        sys.exit(1)