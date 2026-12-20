import sqlite3
from flask import Flask, request, jsonify, g

app = Flask(__name__)
DATABASE = "users.db"
ROLES = ("student", "admin", "instructor")


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    with app.app_context():
        get_db().execute(
            """CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                age INTEGER,
                role TEXT NOT NULL DEFAULT 'student'
            )"""
        )
        get_db().commit()


def row_to_dict(row):
    return dict(row) if row else None


def check_body(data):
    if not isinstance(data, dict):
        return "Request body must be JSON"
    name = str(data.get("name") or "").strip()
    email = str(data.get("email") or "").strip()
    if not name or not email:
        return "Name and email are required"
    if "@" not in email:
        return "Email is not valid"
    age = data.get("age")
    if age is not None and (not isinstance(age, int) or age < 0):
        return "Age must be a positive number"
    if data.get("role", "student") not in ROLES:
        return "Role must be student, admin or instructor"
    return None


@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Not found"}), 404


@app.route("/users", methods=["POST"])
def create_user():
    data = request.get_json(silent=True)
    problem = check_body(data)
    if problem:
        return jsonify({"error": problem}), 400
    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO users (name, email, age, role) VALUES (?, ?, ?, ?)",
            (data["name"].strip(), data["email"].strip(),
             data.get("age"), data.get("role", "student")),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "Email already exists"}), 409
    user = db.execute("SELECT * FROM users WHERE id = ?", (cur.lastrowid,)).fetchone()
    return jsonify(row_to_dict(user)), 201


@app.route("/users", methods=["GET"])
def list_users():
    rows = get_db().execute("SELECT * FROM users ORDER BY id").fetchall()
    return jsonify([row_to_dict(r) for r in rows]), 200


@app.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user = get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if user is None:
        return jsonify({"error": "User not found"}), 404
    return jsonify(row_to_dict(user)), 200


@app.route("/users/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    db = get_db()
    if db.execute("SELECT id FROM users WHERE id = ?", (user_id,)).fetchone() is None:
        return jsonify({"error": "User not found"}), 404
    data = request.get_json(silent=True)
    problem = check_body(data)
    if problem:
        return jsonify({"error": problem}), 400
    try:
        db.execute(
            "UPDATE users SET name = ?, email = ?, age = ?, role = ? WHERE id = ?",
            (data["name"].strip(), data["email"].strip(),
             data.get("age"), data.get("role", "student"), user_id),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "Email already exists"}), 409
    user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    return jsonify(row_to_dict(user)), 200


@app.route("/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    db = get_db()
    cur = db.execute("DELETE FROM users WHERE id = ?", (user_id,))
    db.commit()
    if cur.rowcount == 0:
        return jsonify({"error": "User not found"}), 404
    return jsonify({"message": f"User {user_id} deleted"}), 200


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
