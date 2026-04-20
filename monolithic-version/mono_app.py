"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                    EcoTrack Monolithic Application                            ║
║                    Advanced Networks & Software Project                       ║
╚═══════════════════════════════════════════════════════════════════════════════╝

ARCHITECTURE PATTERN: Monolithic Design with Manual Data Entry

PURPOSE:
  - Central application combining user profiles, resource logging, and analytics
  - Demonstrates UAT (User Acceptance Testing) through manual data entry
  - Validates business logic with real-world user input constraints
  - Provides baseline tracking and delta comparisons

DATA ENTRY STRATEGY:
  - Manual form submission for energy/water readings
  - User baseline configuration (original level setting)
  - Real-time analytics and trend visualization
  - Session-based authentication

DESIGN RATIONALE FOR PROJECT REVIEW:
  ✅ Manual entry simulates realistic user behavior
  ✅ Better for User Acceptance Testing (UAT)
  ✅ Each entry validates input constraints
  ✅ Suitable for development and staging environments
  ✅ Demonstrates state management (sessions, baselines)
  ⚠️  Not suitable for automated load testing (use user-service instead)

DATABASE: Shared with microservices (../shared_ecotrack.db)
  - users: Stores username and authentication
  - logs: Stores energy/water readings with timestamps
  - user_baseline: Stores original levels for comparison

COMPARED TO USER-SERVICE (Microservices):
  - User Service: Automated data generation + API-driven
  - Mono App: Manual entry + UI-driven
  - Data Service: Shared persistence layer
  - Result: Hybrid approach supporting both UAT and CI/CD

USE CASES:
  1. Development: Test real workflows manually
  2. UAT: Validate business logic with real inputs
  3. Journal/Paper: Document hybrid architecture approach
"""

from flask import Flask, request, jsonify, render_template, redirect, session, url_for
import sqlite3
import datetime
import json

app = Flask(__name__, template_folder='../user-service/templates')

# Load the same feature toggle config
with open('../user-service/config.json', 'r') as f:
    config = json.load(f)

# Set secret key for session management
app.secret_key = 'ecotrack_secret_key_2024'

# Single database for monolithic (tightly coupled) - use shared database
import os
DB_PATH = os.path.join(os.path.dirname(__file__), '../shared_ecotrack.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users 
                 (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT, email TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS logs 
                 (id INTEGER PRIMARY KEY, user_id INTEGER, energy REAL, 
                  water REAL, timestamp TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS user_baseline 
                 (id INTEGER PRIMARY KEY, user_id INTEGER UNIQUE, 
                  baseline_energy REAL, baseline_water REAL, set_date TEXT)''')
    
    # Add email column to existing users table if it doesn't exist
    try:
        c.execute("ALTER TABLE users ADD COLUMN email TEXT")
    except sqlite3.OperationalError:
        # Column already exists, ignore error
        pass
    
    # Clean up emails that match usernames (old auto-filled values)
    try:
        # First, show what will be cleaned
        c.execute("SELECT id, username, email FROM users WHERE email IS NOT NULL AND email = username")
        rows_to_fix = c.fetchall()
        if rows_to_fix:
            print(f"Cleaning up {len(rows_to_fix)} auto-filled emails...")
            for row in rows_to_fix:
                print(f"  User {row[0]} ({row[1]}): resetting email from '{row[2]}' to NULL")
            # Now actually clean them
            c.execute("UPDATE users SET email = NULL WHERE email = username")
            print("✅ Email cleanup completed")
    except Exception as e:
        print(f"Note: Could not cleanup emails: {e}")
    
    conn.commit()
    conn.close()

init_db()

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('register.html')
    
    # Handle POST request
    data = request.get_json(silent=True) or request.form
    username = data.get('username')
    password = data.get('password')
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        # Use username as email if not explicitly provided
        email = data.get('email', username) or username
        c.execute("INSERT INTO users (username, password, email) VALUES (?, ?, ?)", (username, password, email))
        conn.commit()
        user_id = c.lastrowid
        if request.method == 'POST' and request.form:
            return f"<h1>Registered Successfully! User ID: {user_id}</h1><a href='/profile/{user_id}'>Go to Profile</a>"
        return jsonify({"message": "User registered", "user_id": user_id})
    except Exception as e:
        return jsonify({"message": "Username already exists"}), 400
    finally:
        conn.close()

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')
    
    # Handle POST request - support both form and JSON
    if request.form:
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        is_form_submit = True
    else:
        data = request.get_json(silent=True) or {}
        username = data.get('username', '').strip()
        password = data.get('password', '').strip()
        is_form_submit = False
    
    print(f"Login attempt - Username: '{username}', Password: '{password}', Form: {is_form_submit}")
    
    if not username or not password:
        if is_form_submit:
            return render_template('login.html', error="Username and password are required")
        return jsonify({"message": "Username and password are required"}), 400
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, username FROM users WHERE username=? AND password=?", (username, password))
    user = c.fetchone()
    conn.close()
    
    print(f"Database lookup result: {user}")
    
    if user:
        user_id = user[0]
        session['user_id'] = user_id
        session['username'] = user[1]
        print(f"Login successful for user {user_id}")
        
        if is_form_submit:
            return redirect(url_for('profile', user_id=user_id))
        return jsonify({"message": "Login successful", "user_id": user_id})
    
    print("Login failed - Invalid credentials")
    if is_form_submit:
        return render_template('login.html', error="Invalid username or password")
    return jsonify({"message": "Invalid credentials"}), 401

@app.route('/log', methods=['POST'])
def log_resource():
    data = request.json
    user_id = data.get('user_id')
    energy = data.get('energy', 0.0)
    water = data.get('water', 0.0)
    timestamp = datetime.datetime.now().isoformat()
    
    print(f"🔍 /log endpoint called:")
    print(f"   User ID: {user_id}")
    print(f"   Energy: {energy}")
    print(f"   Water: {water}")
    print(f"   Timestamp: {timestamp}")
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO logs (user_id, energy, water, timestamp) VALUES (?, ?, ?, ?)",
              (user_id, energy, water, timestamp))
    conn.commit()
    
    # Verify it was inserted
    c.execute("SELECT COUNT(*) FROM logs WHERE user_id=?", (user_id,))
    log_count = c.fetchone()[0]
    print(f"✅ Log saved! Total logs for user {user_id}: {log_count}")
    
    conn.close()
    return jsonify({"message": "Resource logged successfully", "log_id": c.lastrowid})

@app.route('/')
def home():
    return render_template('mono_index.html')

@app.route('/users', methods=['GET'])
def get_users():
    """Return all users as JSON"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT id, username FROM users ORDER BY id DESC")
        users = [{"id": row[0], "username": row[1]} for row in c.fetchall()]
        conn.close()
        return jsonify(users)
    except Exception as e:
        return jsonify([])

@app.route('/debug/users')
def debug_users():
    """Debug endpoint to see all users in database"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT id, username, password FROM users ORDER BY id DESC")
        users = [{"id": row[0], "username": row[1], "password": row[2]} for row in c.fetchall()]
        conn.close()
        return jsonify({
            "total_users": len(users),
            "users": users,
            "db_path": DB_PATH
        })
    except Exception as e:
        return jsonify({"error": str(e)})

@app.route('/user-list')
def user_list():
    """Display all users in a table"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT id, username, email FROM users ORDER BY id DESC")
        users = [{"id": row[0], "username": row[1], "email": row[2] if row[2] else "-"} for row in c.fetchall()]
        conn.close()
        return render_template('mono_user_list.html', users=users)
    except Exception as e:
        print("Error in user_list:", str(e))
        return f"Error generating user list: {str(e)}", 500

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

@app.route('/cleanup-emails', methods=['GET', 'POST'])
def cleanup_emails():
    """Admin function to clean up auto-filled emails - DEV ONLY"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        # Find and fix emails that match usernames
        c.execute("SELECT id, username, email FROM users WHERE email IS NOT NULL AND email = username")
        rows = c.fetchall()
        
        if rows:
            for row in rows:
                c.execute("UPDATE users SET email = NULL WHERE id = ?", (row[0],))
                print(f"✅ Fixed User {row[0]}: {row[1]} - removed email '{row[2]}'")
            conn.commit()
            message = f"✅ Cleaned up {len(rows)} user emails!"
        else:
            message = "✅ No auto-filled emails found. Database is clean!"
        
        conn.close()
        return jsonify({"message": message}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/set-baseline/<int:user_id>', methods=['POST'])
def set_baseline(user_id):
    """Set or update baseline energy and water levels"""
    data = request.json
    baseline_energy = data.get('energy', 0.0)
    baseline_water = data.get('water', 0.0)
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Check if baseline exists
    c.execute("SELECT id FROM user_baseline WHERE user_id=?", (user_id,))
    existing = c.fetchone()
    
    if existing:
        c.execute("UPDATE user_baseline SET baseline_energy=?, baseline_water=?, set_date=? WHERE user_id=?",
                  (baseline_energy, baseline_water, datetime.datetime.now().isoformat(), user_id))
    else:
        c.execute("INSERT INTO user_baseline (user_id, baseline_energy, baseline_water, set_date) VALUES (?, ?, ?, ?)",
                  (user_id, baseline_energy, baseline_water, datetime.datetime.now().isoformat()))
    
    conn.commit()
    conn.close()
    return jsonify({"message": "Baseline set successfully"})

@app.route('/profile/<int:user_id>', methods=['GET'])
def profile(user_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT energy, water, timestamp FROM logs WHERE user_id=?", (user_id,))
    logs = [{"energy": row[0], "water": row[1], "timestamp": row[2]} for row in c.fetchall()]
    
    print(f"📊 Profile view for user {user_id}: Found {len(logs)} logs")
    for log in logs[:3]:  # Show first 3
        print(f"   - Energy: {log['energy']}, Water: {log['water']}, Time: {log['timestamp']}")
    
    # Get baseline levels
    c.execute("SELECT baseline_energy, baseline_water, set_date FROM user_baseline WHERE user_id=?", (user_id,))
    baseline_row = c.fetchone()
    baseline = None
    if baseline_row:
        baseline = {
            "energy": baseline_row[0],
            "water": baseline_row[1],
            "set_date": baseline_row[2]
        }
    
    conn.close()
    
    # Feature Toggle
    analytics = None
    if config.get('premium_view', False):
        total_energy = sum(log.get('energy', 0) for log in logs)
        total_water = sum(log.get('water', 0) for log in logs)
        analytics = {"total_energy": total_energy, "total_water": total_water}
    
    # Return JSON if requested
    if request.args.get('json'):
        return jsonify({
            "user_id": user_id,
            "logs": logs,
            "analytics": analytics,
            "baseline": baseline
        })
    
    return render_template('mono_profile.html', user_id=user_id, logs=logs, analytics=analytics, baseline=baseline)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5003, debug=True)   # ← Changed to 5003