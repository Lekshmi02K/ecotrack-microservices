#!/usr/bin/env python3
"""
Clear all users from the shared database
Keeps table structure intact for fresh data entry
"""

import sqlite3
import os

DB_PATH = "shared_ecotrack.db"

def clear_users():
    if not os.path.exists(DB_PATH):
        print(f"❌ Database not found at {DB_PATH}")
        return
    
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        # Check current users
        c.execute("SELECT COUNT(*) FROM users")
        count = c.fetchone()[0]
        print(f"📊 Current users: {count}")
        
        if count > 0:
            # Delete all users
            c.execute("DELETE FROM users")
            conn.commit()
            print(f"✅ Deleted {c.rowcount} users")
            
            # Also clear logs
            c.execute("DELETE FROM logs")
            conn.commit()
            print(f"✅ Deleted all logs")
            
            # Verify
            c.execute("SELECT COUNT(*) FROM users")
            new_count = c.fetchone()[0]
            print(f"✅ Database now has {new_count} users")
        else:
            print("✅ Database already empty")
        
        conn.close()
        print("\n📝 Table structure preserved - ready for new users!")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🗑️  Clear Users Script")
    print("="*50)
    clear_users()
    print("="*50)
    print("✅ Done!")
