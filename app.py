"""
QuizFlow – Flask Backend
Handles quiz results, leaderboard, user stats & load simulation for auto-scaling demos.
"""

from flask import Flask, jsonify, request, send_file, session
from flask_cors import CORS
import time, random, psutil, os
from datetime import datetime


app = Flask(__name__)
app.secret_key = "secret123"

CORS(app)

# ── Login System (ADDED without modifying existing code) ─────────────

users_db = {
    "aryan": {
        "password": "123",
        "name": "Aryan Kumar"
    },
    "kanchan": {
        "password": "123",
        "name": "Kanchan Phogat"
    },
    "rahul": {
        "password": "123",
        "name": "Rahul Mehta"
    }
}

@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")

    if not username:
        return jsonify({"error": "Enter your name"}), 400

    session["user"] = username

    # Add user to leaderboard if not exists
    exists = any(u["name"] == username for u in leaderboard)

    if not exists:
        leaderboard.append({
            "id": len(leaderboard) + 1,
            "name": username,
            "points": 0,
            "accuracy": 0,
            "rank": len(leaderboard) + 1
        })

    return jsonify({"message": "Login successful"})

@app.route("/logout")
def logout():
    session.pop("user", None)
    return jsonify({"message": "Logged out"})


# ── User info route ─────────────
@app.route("/api/me")
def get_user():
    user = session.get("user")

    if not user:
        return jsonify({"error": "Not logged in"}), 401

    return jsonify({
        "username": user,
        "name": users_db.get(user, {}).get("name", user),
        "initials": user[:2].upper(),
        "level": 1,
        "points": 0
    })
@app.route("/")
def home():
    return send_file("login.html")

@app.route("/index.html")
def index():
    if "user" not in session:
        return send_file("login.html")
    return send_file("index.html")


START_TIME = time.time()

# ── In-memory stores (swap with PostgreSQL / Redis in production) ─────────────

leaderboard = []
    

user_stats = {
    "aryan_kumar": {
        "name": "Aryan Kumar",
        "level": 12,
        "points": 3420,
        "quizzes_completed": 47,
        "accuracy": 78,
        "streak": 5,
        "history": [
            {"quiz":"Science - Space","score":280,"accuracy":80,"time":252,"status":"passed","date":"2026-04-09"},
            {"quiz":"World History",  "score":190,"accuracy":65,"time":410,"status":"average","date":"2026-04-08"},
            {"quiz":"Tech & Coding",  "score":340,"accuracy":95,"time":200,"status":"excellent","date":"2026-04-07"},
        ]
    }
}

# ── Health & Metrics ──────────────────────────────────────────────────────────

@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "instance": os.environ.get("HOSTNAME","local"),
        "version": "2.0.0"
    })


@app.route("/metrics")
def metrics():
    cpu = psutil.cpu_percent(interval=0.3)
    mem = psutil.virtual_memory()

    return jsonify({
        "cpu_percent": cpu,
        "memory_percent": mem.percent,
        "memory_used_mb": round(mem.used/1024/1024, 1),
        "memory_total_mb": round(mem.total/1024/1024, 1),
        "active_users": random.randint(20, 300),
        "requests_per_sec": round(random.uniform(10, 200), 1),
        "avg_quiz_duration": round(random.uniform(3, 8), 1),
        "instance_id": os.environ.get("HOSTNAME","local"),
        "uptime_seconds": round(time.time() - START_TIME),
    })


# ── Leaderboard ───────────────────────────────────────────────────────────────

@app.route("/api/leaderboard")
def get_leaderboard():
    return jsonify({
        "leaderboard": leaderboard,
        "total": len(leaderboard)
    })


# ── Load Simulation (auto-scaling demo) ───────────────────────────────────────

@app.route("/simulate-load", methods=["POST"])
def simulate_load():

    data = request.get_json() or {}

    duration = min(int(data.get("duration_seconds", 5)), 30)

    intensity = float(data.get("intensity", 0.5))

    end_time = time.time() + duration

    while time.time() < end_time:
        [x**2 for x in range(int(8000 * intensity))]

    return jsonify({
        "message": "Load simulation complete",
        "duration_seconds": duration,
        "intensity": intensity,
        "instance": os.environ.get("HOSTNAME","local"),
    })


# ── Entry Point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":

    port = int(os.environ.get("PORT", 5000))

    debug = os.environ.get("FLASK_ENV") == "development"

    app.run(host="0.0.0.0", port=port, debug=debug)