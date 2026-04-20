#!/usr/bin/env python3
"""
Migration script to fix NULL email values in shared_ecotrack.db
Sets email = username for any records where email is NULL
"""

import sqlite3
import os

DB_PATH = "shared_ecotrack.db"

def fix_emails():
    if not os.path.exists(DB_PATH):
        print(f"❌ Database not found at {DB_PATH}")
        return
    
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        # Get users with NULL emails
        c.execute("SELECT id, username, email FROM users WHERE email IS NULL OR email = ''")
        null_users = c.fetchall()
        
        if null_users:
            print(f"\n📋 Found {len(null_users)} users with NULL/empty emails:")
            for user_id, username, email in null_users:
                print(f"  - ID {user_id}: {username} (email: {email})")
            
            # Update NULL emails to username
            c.execute("UPDATE users SET email = username WHERE email IS NULL OR email = ''")
            conn.commit()
            
            print(f"\n✅ Updated {c.rowcount} users: email set to username")
            
            # Verify
            c.execute("SELECT id, username, email FROM users")
            print(f"\n📊 All users now:")
            for user_id, username, email in c.fetchall():
                print(f"  - ID {user_id}: {username} → {email}")
        else:
            print("✅ All users already have valid emails!")
        
        conn.close()
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🔧 Email Migration Script")
    print("="*50)
    fix_emails()
    print("="*50)
    print("✅ Migration complete!")
