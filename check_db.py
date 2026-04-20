#!/usr/bin/env python3
"""
Debug script to check database contents
"""

import sqlite3
import os

DB_PATH = "shared_ecotrack.db"

def check_db():
    if not os.path.exists(DB_PATH):
        print(f"❌ Database not found at {DB_PATH}")
        return
    
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        # Check users
        print("\n📋 USERS TABLE:")
        print("="*60)
        c.execute("SELECT id, username, email, password FROM users ORDER BY id")
        users = c.fetchall()
        if users:
            for user in users:
                print(f"  ID: {user[0]}, Username: {user[1]}, Email: {user[2]}, Password: {user[3]}")
        else:
            print("  (no users)")
        
        # Check logs
        print("\n📊 LOGS TABLE:")
        print("="*60)
        c.execute("SELECT id, user_id, energy, water, timestamp FROM logs ORDER BY id DESC LIMIT 20")
        logs = c.fetchall()
        if logs:
            for log in logs:
                print(f"  Log ID: {log[0]}, User ID: {log[1]}, Energy: {log[2]}, Water: {log[3]}, Time: {log[4]}")
        else:
            print("  (no logs)")
        
        # Check baselines
        print("\n📈 BASELINE TABLE:")
        print("="*60)
        c.execute("SELECT id, user_id, baseline_energy, baseline_water, set_date FROM user_baseline ORDER BY id")
        baselines = c.fetchall()
        if baselines:
            for baseline in baselines:
                print(f"  User ID: {baseline[1]}, Energy: {baseline[2]}, Water: {baseline[3]}, Date: {baseline[4]}")
        else:
            print("  (no baselines)")
        
        conn.close()
        print("\n" + "="*60)
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🔍 Database Debug Check")
    check_db()
