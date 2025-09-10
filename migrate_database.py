#!/usr/bin/env python3
"""
Database migration script to add flexible deadline columns
"""

import sqlite3
import os
from datetime import datetime
import config

def migrate_database():
    """Add new columns to existing database"""
    db_path = config.DATABASE_URL.replace('sqlite:///', '')
    
    print(f"🔄 Migrating database: {db_path}")
    
    if not os.path.exists(db_path):
        print("✅ No existing database found. New database will be created with all columns.")
        return True
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if new columns already exist
        cursor.execute("PRAGMA table_info(groups)")
        columns = [column[1] for column in cursor.fetchall()]
        
        migrations_needed = []
        if 'deadline_hour' not in columns:
            migrations_needed.append('deadline_hour')
        if 'deadline_minute' not in columns:
            migrations_needed.append('deadline_minute') 
        if 'timezone' not in columns:
            migrations_needed.append('timezone')
        
        if not migrations_needed:
            print("✅ Database is already up to date!")
            return True
        
        print(f"📝 Adding new columns: {', '.join(migrations_needed)}")
        
        # Add new columns with default values
        if 'deadline_hour' in migrations_needed:
            cursor.execute(f"ALTER TABLE groups ADD COLUMN deadline_hour INTEGER DEFAULT {config.REPORT_DEADLINE_HOUR}")
            print(f"   ✅ Added deadline_hour column (default: {config.REPORT_DEADLINE_HOUR})")
        
        if 'deadline_minute' in migrations_needed:
            cursor.execute(f"ALTER TABLE groups ADD COLUMN deadline_minute INTEGER DEFAULT {config.REPORT_DEADLINE_MINUTE}")
            print(f"   ✅ Added deadline_minute column (default: {config.REPORT_DEADLINE_MINUTE})")
        
        if 'timezone' in migrations_needed:
            cursor.execute(f"ALTER TABLE groups ADD COLUMN timezone TEXT DEFAULT 'Asia/Tashkent'")
            print(f"   ✅ Added timezone column (default: Asia/Tashkent)")
        
        # Update any existing groups with default values
        cursor.execute("SELECT COUNT(*) FROM groups")
        group_count = cursor.fetchone()[0]
        
        if group_count > 0:
            print(f"🔄 Updating {group_count} existing groups with default deadline settings...")
            
            # Update groups that have NULL values
            if 'deadline_hour' in migrations_needed:
                cursor.execute(f"UPDATE groups SET deadline_hour = {config.REPORT_DEADLINE_HOUR} WHERE deadline_hour IS NULL")
            
            if 'deadline_minute' in migrations_needed:
                cursor.execute(f"UPDATE groups SET deadline_minute = {config.REPORT_DEADLINE_MINUTE} WHERE deadline_minute IS NULL")
            
            if 'timezone' in migrations_needed:
                cursor.execute(f"UPDATE groups SET timezone = 'Asia/Tashkent' WHERE timezone IS NULL")
        
        conn.commit()
        conn.close()
        
        print("✅ Database migration completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        return False

def main():
    """Main migration function"""
    print("🗄️  Database Migration Tool")
    print("=" * 40)
    
    success = migrate_database()
    
    if success:
        print("\n🎉 Migration completed! You can now start the bot.")
        
        # Test the migration
        try:
            from database import create_tables
            create_tables()
            print("✅ Database schema validation passed!")
        except Exception as e:
            print(f"⚠️  Warning: Schema validation failed: {e}")
            print("You may need to recreate the database.")
    else:
        print("\n❌ Migration failed. Please check the error messages above.")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
