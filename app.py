"""Team Availability Tracker - Flask + SQLite backend."""
import os
import sqlite3

from flask import Flask, g, jsonify, request, send_from_directory

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SAMPLE_MEMBERS = [
    ("Aarav Mehta", "Product Manager", 1),
    ("Priya Nair", "Frontend Developer", 1),
    ("Rohan Verma", "Backend Developer", 0),
    ("Sneha Reddy", "UI/UX Designer", 1),
    ("Karthik Iyer", "QA Engineer", 0),
    ("Meera Joshi", "DevOps Engineer", 1),
    ("Imran Shaikh", "Data Analyst", 0),
]


def create_app(db_path=None):
    app = Flask(__name__, static_folder="static", static_url_path="/static")
    app.config["DATABASE"] = db_path or os.path.join(BASE_DIR, "team.db")

    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(_exc):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    def init_db():
        """Create the members table and seed it only when it is empty."""
        db = sqlite3.connect(app.config["DATABASE"])
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS members (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                name      TEXT    NOT NULL,
                role      TEXT    NOT NULL,
                available INTEGER NOT NULL DEFAULT 0 CHECK (available IN (0, 1))
            )
            """
        )
        if db.execute("SELECT COUNT(*) FROM members").fetchone()[0] == 0:
            db.executemany(
                "INSERT INTO members (name, role, available) VALUES (?, ?, ?)",
                SAMPLE_MEMBERS,
            )
        db.commit()
        db.close()

    def row_to_dict(row):
        return {
            "id": row["id"],
            "name": row["name"],
            "role": row["role"],
            "available": bool(row["available"]),
        }

    @app.get("/")
    def index():
        return send_from_directory(app.static_folder, "index.html")

    @app.get("/members")
    def list_members():
        rows = get_db().execute("SELECT * FROM members ORDER BY id").fetchall()
        return jsonify([row_to_dict(r) for r in rows])

    @app.patch("/members/<int:member_id>")
    def update_member(member_id):
        data = request.get_json(silent=True)
        if not isinstance(data, dict) or not isinstance(data.get("available"), bool):
            return jsonify(error="Body must be JSON like {\"available\": true}."), 400

        db = get_db()
        cur = db.execute(
            "UPDATE members SET available = ? WHERE id = ?",
            (1 if data["available"] else 0, member_id),
        )
        db.commit()
        if cur.rowcount == 0:
            return jsonify(error="Member not found."), 404

        row = db.execute("SELECT * FROM members WHERE id = ?", (member_id,)).fetchone()
        return jsonify(row_to_dict(row))

    init_db()
    return app


if __name__ == "__main__":
    create_app().run(debug=True, port=int(os.environ.get("PORT", 5000)))
