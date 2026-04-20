from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import random

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///data_database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Enable CORS for User Service
CORS(app, resources={r"/*": {"origins": ["http://localhost:5000", "http://127.0.0.1:5000"]}})

db = SQLAlchemy(app)

class ResourceLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    energy = db.Column(db.Float, nullable=False)
    water = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.String(50), default=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

@app.route('/', methods=['GET'])
def root():
    return jsonify({
        "message": "Data Service is running",
        "endpoints": ["/log"],
        "status": "OK"
    })

@app.route('/logs', methods=['GET'])
def get_logs():
    try:
        logs = ResourceLog.query.order_by(ResourceLog.id.desc()).limit(10).all()
        return jsonify([
            {
                "id": l.id,
                "user_id": l.user_id,
                "energy": l.energy,
                "water": l.water,
                "timestamp": l.timestamp
            } for l in logs
        ])
    except Exception as e:
        print("ERROR in /logs:", str(e))
        return jsonify({"message": "Could not fetch logs"}), 500
    

@app.route('/admin-stats', methods=['GET'])
def admin_stats():
    try:
        # Get all logs
        logs = ResourceLog.query.all()
        
        total_logs = len(logs)
        total_energy = sum(log.energy for log in logs)
        total_water = sum(log.water for log in logs)
        
        # Get unique users who have logged data
        user_ids = set(log.user_id for log in logs)
        
        return jsonify({
            "total_users": len(user_ids),      # Unique users who logged resources
            "total_energy": round(total_energy, 2),
            "total_water": round(total_water, 2),
            "total_logs": total_logs,
            "logs": [{
                "timestamp": log.timestamp,
                "user_id": log.user_id,
                "energy": log.energy,
                "water": log.water
            } for log in logs]
        })
    except Exception as e:
        print("Admin Stats Error:", str(e))
        return jsonify({
            "total_users": 0,
            "total_energy": 0,
            "total_water": 0,
            "total_logs": 0,
            "logs": []
        })

@app.route('/log', methods=['POST'])
def add_log():
    try:
        data = request.get_json() or {}
        metadata = data.get('metadata', {}) if isinstance(data.get('metadata', {}), dict) else {}

        user_id = data.get('user_id') or metadata.get('user_id')
        energy = data.get('energy') or metadata.get('energy') or data.get('value')
        water = data.get('water') or metadata.get('water') or 0.0

        if not user_id or energy is None:
            return jsonify({"message": "user_id and energy are required"}), 400

        new_log = ResourceLog(
            user_id=int(user_id),
            energy=float(energy),
            water=float(water)
        )
        db.session.add(new_log)
        db.session.commit()

        return jsonify({
            "message": "Resource logged successfully",
            "user_id": new_log.user_id,
            "energy": new_log.energy,
            "water": new_log.water,
            "timestamp": new_log.timestamp
        })
    except Exception as e:
        print("ERROR in /log:", str(e))
        return jsonify({"message": "Server error logging data"}), 500

@app.route('/bulk-load', methods=['POST'])
def bulk_load():
    """Generate test data for automated testing - DEV/TEST ONLY"""
    try:
        data = request.get_json() or {}
        user_id = data.get('user_id')
        count = data.get('count', 10)
        
        if not user_id:
            return jsonify({"message": "user_id is required"}), 400
        
        for i in range(count):
            new_log = ResourceLog(
                user_id=int(user_id),
                energy=round(random.uniform(40, 120), 1),
                water=round(random.uniform(15, 55), 1)
            )
            db.session.add(new_log)
        
        db.session.commit()
        return jsonify({"message": f"Generated {count} test logs for user {user_id}"}), 201
    except Exception as e:
        print("ERROR in /bulk-load:", str(e))
        return jsonify({"message": "Server error generating test data"}), 500

@app.route('/clear-logs', methods=['POST'])
def clear_logs():
    """Clear all logs - DEV/TEST ONLY"""
    try:
        ResourceLog.query.delete()
        db.session.commit()
        return jsonify({"message": "All logs cleared"}), 200
    except Exception as e:
        print("ERROR in /clear-logs:", str(e))
        return jsonify({"message": "Server error clearing logs"}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    print("🚀 Data Service running on http://localhost:5002")
    app.run(host='0.0.0.0', port=5002, debug=True)