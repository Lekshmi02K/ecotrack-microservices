import datetime
from random import random

from flask import Flask, redirect, request, jsonify, render_template
import sqlite3
import json
import os
import requests
from tensorflow import string
from datetime import datetime   # ← Make sure this import is at the top

app = Flask(__name__, template_folder='templates')

# Load feature toggle
try:
    with open('config.json', 'r') as f:
        config = json.load(f)
except:
    config = {"premium_view": True}

# Use shared database with mono app and data-service
DB_PATH = os.path.join(os.path.dirname(__file__), '../shared_ecotrack.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users 
                 (id INTEGER PRIMARY KEY, 
                  username TEXT UNIQUE, 
                  email TEXT,
                  password TEXT)''')
    
    # Add password column to existing users table if it doesn't exist
    try:
        c.execute("ALTER TABLE users ADD COLUMN password TEXT")
    except sqlite3.OperationalError:
        # Column already exists or other error, ignore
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
    
    # Populate missing passwords for existing users (set password = username)
    try:
        c.execute("UPDATE users SET password = username WHERE password IS NULL OR password = ''")
    except Exception as e:
        print(f"Note: Could not update missing passwords: {e}")
    
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def home():
    return render_template('admin_login.html')

# Admin Login Page
@app.route('/admin-login')
def admin_login():
    return render_template('admin_login.html')

# Protected Admin Dashboard
@app.route('/admin')
def admin():
    # Check if user is logged in using localStorage flag (passed via query or cookie)
    if request.args.get('logged_in') != 'true':
        return redirect('/admin-login')
    return render_template('admin.html')


@app.route('/main')
def mainadmin():
    return render_template('index.html') 
# ====================== LOGIN ROUTE ======================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')

    try:
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form

        username = data.get('username', '').strip()
        password = data.get('password', '').strip()

        if not username or not password:
            return jsonify({"message": "Username and password are required"}), 400

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT id FROM users WHERE username = ? AND password = ?", 
                  (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            user_id = user[0]
            return redirect(f'/report?user_id={user_id}')
        else:
            # For better debugging during development
            return render_template('login.html', error="Invalid username or password. Please check and try again.")

    except Exception as e:
        print("Login Error:", str(e))
        return render_template('login.html', error="Something went wrong. Please try again.")

# @app.route('/register', methods=['POST', 'GET'])

# #===================== REGISTER ROUTE ======================
# def register():
#     if request.method == 'GET':
#         return render_template('register.html')
    
#     try:
#         # Handle both JSON and form submissions
#         data = request.get_json(silent=True) or request.form
        
#         if not data:
#             print("No data received")
#             return jsonify({"message": "No data received"}), 400

#         username = data.get('username', '').strip()
#         email = data.get('email', '').strip()
#         password = data.get('password', '').strip()

#         print(f"Register attempt - Username: '{username}', Email: '{email}', Password: '*****'")

#         if not username:
#             return jsonify({"message": "Username is required!"}), 400
        
#         # If email is not provided, use username as email
#         if not email:
#             email = username
        
#         # If password not provided (from JSON call), use username as password
#         if not password:
#             password = username

#         conn = sqlite3.connect(DB_PATH)
#         c = conn.cursor()
        
#         c.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)", 
#                   (username, email, password))
#         conn.commit()
#         user_id = c.lastrowid
#         conn.close()

#         print(f"✅ Profile added successfully! ID: {user_id}")
        
#         # If form submission, return HTML response
#         if request.form:
#             return f"<h1>✅ Registered Successfully!</h1><p>User ID: {user_id}</p><p>Username: {username}</p><p>Email: {email}</p><a href='/user-list'>View All Users</a>"
        
#         # If JSON request, return JSON response
#         return jsonify({
#             "message": "Profile added successfully!", 
#             "user_id": user_id,
#             "username": username,
#             "email": email
#         })

#     except sqlite3.IntegrityError:
#         print("❌ Username already exists")
#         return jsonify({"message": "Username already exists! Choose another."}), 400
#     except Exception as e:
#         print("❌ Unexpected error:", str(e))
#         return jsonify({"message": f"Server error: {str(e)}"}), 500

# Helper: Generate random password
import string
import random

# Safe password generator
def generate_password(length=8):
    # Use the full module name to avoid any conflict
    characters = string.ascii_letters + string.digits + "!@#$%^&*"
    password = ''.join(random.choice(characters) for _ in range(length))
    return password

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('register.html')

    try:
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form

        username = data.get('username', '').strip()
        email = data.get('email', '').strip()

        if not username:
            return jsonify({"message": "Username is required"}), 400

        if not email:
            email = f"{username.lower()}@ecotrack.com"

        # Auto-generate password when admin adds user
        password = generate_password(8)

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()

        c.execute("""INSERT INTO users (username, email, password) 
                     VALUES (?, ?, ?)""", (username, email, password))
        
        conn.commit()
        user_id = c.lastrowid
        conn.close()

        # Success message with generated password (Important for Admin)
        success_message = f"""
        User created successfully!<br>
        <strong>Username:</strong> {username}<br>
        <strong>Email:</strong> {email}<br>
        <strong>Temporary Password:</strong> {password}<br><br>
        Please share this password with the user.
        """

        return jsonify({
            "message": "User registered successfully",
            "user_id": user_id,
            "username": username,
            "email": email,
            "temporary_password": password,
            "display_message": success_message
        })

    except sqlite3.IntegrityError:
        return jsonify({"message": "Username or Email already exists!"}), 400
    except Exception as e:
        return jsonify({"message": str(e)}), 500
@app.route('/users', methods=['GET'])
def get_users():
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT id, username, email FROM users ORDER BY id DESC")
        users = [{"id": row[0], "username": row[1], "email": row[2]} for row in c.fetchall()]
        conn.close()
        print(f"Returning {len(users)} users")
        return jsonify(users)
    except Exception as e:
        print("Error fetching users:", str(e))
        return jsonify([])

@app.route('/user-list')
def user_list():
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT id, username, email FROM users ORDER BY id DESC")
        users = [{"id": row[0], "username": row[1], "email": row[2] if row[2] else "-"} for row in c.fetchall()]
        conn.close()
        return render_template('user_list.html', users=users)
    except Exception as e:
        print("Error rendering user list:", str(e))
        return "Error generating user list", 500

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

@app.route('/report')
def report():
    try:
        user_id = request.args.get('user_id', type=int)

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT id, username, email FROM users ORDER BY id DESC")
        users = [{"id": row[0], "username": row[1], "email": row[2]} for row in c.fetchall()]

        selected_user = None
        if user_id:
            selected_user = next((u for u in users if u['id'] == user_id), None)

        conn.close()

        logs = []
        try:
            r = requests.get('http://data-service:5002/logs', timeout=3)
            if r.ok:
                logs = r.json()
        except Exception as ex:
            print("Error fetching logs in report route:", ex)

        selected_logs = []
        if user_id:
            selected_logs = [l for l in logs if str(l.get('user_id')) == str(user_id)]

        last_energy = request.args.get('last_energy')
        last_water = request.args.get('last_water')
        last_timestamp = request.args.get('last_timestamp')

        return render_template('report.html', users=users, selected_user=selected_user, selected_logs=selected_logs, all_logs=logs, user_id=user_id,
                               last_energy=last_energy, last_water=last_water, last_timestamp=last_timestamp)
    except Exception as e:
        print("Error rendering report:", str(e))
        return "Error generating report", 500

@app.route('/current-levels')
def current_levels_page():
    """Display current energy and water levels for a user"""
    return render_template('current_levels.html')

@app.route('/api/user/<int:user_id>/last-log', methods=['GET'])
def get_last_log(user_id):
    """Get the latest energy and water reading for a user"""
    try:
        logs = []
        try:
            r = requests.get('http://data-service:5002/logs', timeout=3)
            if r.ok:
                logs = r.json()
        except Exception as ex:
            print("Error fetching logs:", ex)
        
        user_logs = [l for l in logs if str(l.get('user_id')) == str(user_id)]
        if user_logs:
            last_log = user_logs[-1]  # Get last log
            return jsonify({
                "user_id": user_id,
                "energy": last_log.get('energy', 0),
                "water": last_log.get('water', 0),
                "timestamp": last_log.get('timestamp', '')
            })
        return jsonify({"error": "No logs found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/user/<int:user_id>/logs', methods=['GET'])
def get_user_logs(user_id):
    """Get logs for a user with optional limit"""
    try:
        limit = request.args.get('limit', default=10, type=int)
        
        logs = []
        try:
            r = requests.get('http://data-service:5002/logs', timeout=3)
            if r.ok:
                logs = r.json()
        except Exception as ex:
            print("Error fetching logs:", ex)
        
        user_logs = [l for l in logs if str(l.get('user_id')) == str(user_id)]
        return jsonify(user_logs[-limit:])  # Return last N logs
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# @app.route('/api/user/<int:user_id>/log', methods=['POST'])
# def log_resource_api(user_id):
#     """API endpoint to log resource usage"""
#     try:
#         data = request.json
#         energy = data.get('energy', 0)
#         water = data.get('water', 0)
        
#         # Call data-service to log
#         r = requests.post('http://data-service:5002/log', 
#                          json={'user_id': user_id, 'energy': energy, 'water': water},
#                          timeout=3)
        
#         if r.ok:
#             return jsonify({"message": "Resource logged successfully"}), 201
#         else:
#             return jsonify({"error": "Error logging resource"}), 400
#     except Exception as e:
#         print("Error logging resource:", str(e))
#         return jsonify({"error": str(e)}), 500
@app.route('/log', methods=['POST'])
def log_resource():
    try:
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form.to_dict()

        user_id = data.get('user_id')
        energy = float(data.get('energy', 0))
        water = float(data.get('water', 0))

        if not user_id:
            return jsonify({"message": "user_id is required"}), 400

        # Call Data Service (Microservices Communication)
        payload = {
            "user_id": int(user_id),
            "energy": energy,
            "water": water
        }

        response = requests.post('http://localhost:5002/log', json=payload)

        if response.status_code == 200:
            return redirect(f'/report?user_id={user_id}')
        else:
            return jsonify({"message": "Failed to log data"}), 500

    except Exception as e:
        print("Log Error:", str(e))
        return jsonify({"message": "Error logging resource"}), 500

# ====================== ADMIN API ENDPOINTS (Added) ======================

# @app.route('/admin-stats', methods=['GET'])
# def admin_stats():
#     """Returns statistics for Admin Dashboard"""
#     try:
#         conn = sqlite3.connect(DB_PATH)
#         c = conn.cursor()
        
#         # Total Users (This should match your user list)
#         c.execute("SELECT COUNT(*) FROM users")
#         total_users = c.fetchone()[0]
        
#         # Total Logs & Resource Summary
#         try:
#             c.execute("SELECT COUNT(*), SUM(energy), SUM(water) FROM logs")
#             result = c.fetchone()
#             total_logs = result[0] or 0
#             total_energy = round(result[1] or 0, 1)
#             total_water = round(result[2] or 0, 1)
#         except:
#             total_logs = total_energy = total_water = 0
        
#         # Recent Logs
#         c.execute("""SELECT timestamp, user_id, energy, water 
#                      FROM logs 
#                      ORDER BY id DESC LIMIT 50""")
#         logs = [
#             {
#                 "timestamp": row[0] or "N/A",
#                 "user_id": row[1],
#                 "energy": row[2],
#                 "water": row[3]
#             } for row in c.fetchall()
#         ]
        
#         conn.close()
#         print(f"Admin Stats - Total Users: {total_users}")   # For debugging
        
#         return jsonify({
#             "total_users": total_users,
#             "total_energy": total_energy,
#             "total_water": total_water,
#             "total_logs": total_logs,
#             "logs": logs
#         })
#     except Exception as e:
#         print("Admin stats error:", str(e))
#         return jsonify({
#             "total_users": 0,
#             "total_energy": 0,
#             "total_water": 0,
#             "total_logs": 0,
#             "logs": []
#         })

@app.route('/admin-stats', methods=['GET'])
def admin_stats():
    try:
        # Fetch from Data Service instead of local DB
        r = requests.get('http://localhost:5002/admin-stats', timeout=3)

        if r.ok:
            return jsonify(r.json())
        else:
            return jsonify({
                "total_users": 0,
                "total_energy": 0,
                "total_water": 0,
                "total_logs": 0,
                "logs": []
            })
    except Exception as e:
        print("Admin stats error:", str(e))
        return jsonify({
            "total_users": 0,
            "total_energy": 0,
            "total_water": 0,
            "total_logs": 0,
            "logs": []
        })
@app.route('/bulk-load', methods=['POST'])
def bulk_load():
    """Seed Test Data Button"""
    try:
        data = request.get_json()
        count = data.get('count', 10)
        
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        for i in range(count):
            energy = round(40 + i * 8 % 70, 1)
            water = round(15 + i * 3 % 35, 1)
            timestamp = datetime.now().strftime("%H:%M:%S")
            c.execute("INSERT INTO logs (user_id, energy, water, timestamp) VALUES (?, ?, ?, ?)",
                      (1, energy, water, timestamp))   # Default user_id = 1
        
        conn.commit()
        conn.close()
        
        return jsonify({"message": f"✅ {count} test logs generated successfully!"})
    except Exception as e:
        return jsonify({"message": f"Error: {str(e)}"}), 500


@app.route('/clear-logs', methods=['DELETE'])
def clear_logs():
    """Clear All Logs Button"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("DELETE FROM logs")
        conn.commit()
        conn.close()
        return jsonify({"message": "🗑️ All logs cleared successfully!"})
    except Exception as e:
        return jsonify({"message": f"Error: {str(e)}"}), 500
@app.route('/debug-logs')
def debug_logs():
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = c.fetchall()
        
        c.execute("SELECT COUNT(*) FROM logs")
        log_count = c.fetchone()[0]
        
        c.execute("SELECT * FROM logs ORDER BY id DESC LIMIT 5")
        recent_logs = c.fetchall()
        
        conn.close()
        
        return jsonify({
            "db_path": DB_PATH,
            "tables": tables,
            "total_logs": log_count,
            "recent_logs": recent_logs
        })
    except Exception as e:
        return jsonify({"error": str(e), "db_path": DB_PATH})
# ====================== EXISTING CODE (Unchanged) ======================

if __name__ == '__main__':
    print("🚀 EcoTrack User Service running on http://localhost:5000")
    print("→ Main Dashboard : http://localhost:5000")
    print("→ Admin Login    : http://localhost:5000/admin-login")
    app.run(host='0.0.0.0', port=5000, debug=True)