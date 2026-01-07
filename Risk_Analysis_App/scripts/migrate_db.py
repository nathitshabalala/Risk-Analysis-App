"""
Database Migration Script
Adds the mitigation_status column to existing threats table
"""
import sqlite3
import os

def migrate_database():
    db_path = 'risk_analysis.db'
    
    if not os.path.exists(db_path):
        print("No database found. Please run init_db.py first.")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check if mitigation_status column exists
        cursor.execute("PRAGMA table_info(threats)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'mitigation_status' not in columns:
            print("Adding mitigation_status column to threats table...")
            cursor.execute("""
                ALTER TABLE threats 
                ADD COLUMN mitigation_status VARCHAR(20) DEFAULT 'pending'
            """)
            
            # Update existing threats based on whether they have countermeasures
            cursor.execute("""
                UPDATE threats 
                SET mitigation_status = CASE 
                    WHEN countermeasure IS NOT NULL AND countermeasure != '' 
                    THEN 'completed' 
                    ELSE 'pending' 
                END
            """)
            
            conn.commit()
            print("✓ Database migration completed successfully!")
            print("✓ Added mitigation_status column")
            print("✓ Updated existing threats with appropriate status")
        else:
            print("Database is already up to date.")
    
    except Exception as e:
        print(f"Error during migration: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == '__main__':
    migrate_database()
