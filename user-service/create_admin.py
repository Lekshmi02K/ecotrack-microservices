import sqlite3

conn = sqlite3.connect('database.db')
c = conn.cursor()

# Change these values as you like
admin_username = "admin"
admin_email = "admin@ecotrack.com"
admin_password = "admin123"   # Use a simple password for demo only

try:
    c.execute("INSERT INTO users (username, email, password, is_admin) VALUES (?, ?, ?, ?)", 
              (admin_username, admin_email, admin_password, 1))  # 1 = admin
    conn.commit()
    print("✅ Admin created successfully!")
    print(f"Username: {admin_username}")
    print(f"Password: {admin_password}")
except Exception as e:
    print("Error (maybe admin already exists):", e)

conn.close()