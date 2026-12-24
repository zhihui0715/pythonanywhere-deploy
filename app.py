import sqlite3
from pathlib import Path

from flask import Flask, redirect, render_template, request, url_for

SITE_NAME = "My first PythonAnywhere website"

# Full path, because PythonAnywhere does not start the app from this folder.
DATABASE = Path(__file__).resolve().parent / "demo.db"

app = Flask(__name__)


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db()
    conn.execute(
        "CREATE TABLE IF NOT EXISTS messages ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "name TEXT NOT NULL, "
        "message TEXT NOT NULL)"
    )
    conn.commit()
    conn.close()


# Runs on import, because PythonAnywhere never reaches the __main__ block below.
create_table()


@app.route("/")
def home():
    conn = get_db()
    messages = conn.execute("SELECT * FROM messages ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("index.html", site_name=SITE_NAME, messages=messages)


@app.route("/add", methods=["POST"])
def add_message():
    name = request.form.get("name", "").strip()[:50]
    message = request.form.get("message", "").strip()[:200]
    if name and message:
        conn = get_db()
        conn.execute(
            "INSERT INTO messages (name, message) VALUES (?, ?)", (name, message)
        )
        conn.commit()
        conn.close()
    return redirect(url_for("home"))


@app.route("/delete/<int:message_id>", methods=["POST"])
def delete_message(message_id):
    conn = get_db()
    conn.execute("DELETE FROM messages WHERE id = ?", (message_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("home"))


# Only used on your own laptop: python app.py
if __name__ == "__main__":
    app.run(debug=True)
