from flask import Flask, render_template
from pathlib import Path
import sqlite3

app = Flask(__name__)
DB_PATH = Path(__file__).resolve().parent.parent / "database" / "nfl_database.db"

def get_db_connection():
    conn = sqlite3.connect(DB_PATH.as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/")
def index():
    return render_template("index.html", show_records=False, show_summary=False)

@app.route("/records")
def records():
    conn = get_db_connection()
    try:
        teams = conn.execute("SELECT * FROM nfl_teams").fetchall()
    finally:
        conn.close()

    chart_data = {}
    for team in teams:
        conf = team["team_conference"]
        chart_data[conf] = chart_data.get(conf, 0) + 1

    return render_template(
        "index.html",
        show_records=True,
        show_summary=False,
        teams=teams,
        chart_labels=list(chart_data.keys()),
        chart_values=list(chart_data.values())
    )

@app.route("/summary")
def summary():
    conn = get_db_connection()
    try:
        total_teams = conn.execute("SELECT COUNT(*) FROM nfl_teams").fetchone()[0]
        matching_ids = conn.execute("SELECT COUNT(*) FROM nfl_teams WHERE id_match = 1").fetchone()[0]
        conf_counts = conn.execute(
            "SELECT team_conference, COUNT(*) as count FROM nfl_teams GROUP BY team_conference"
        ).fetchall()
    finally:
        conn.close()

    return render_template(
        "index.html",
        show_records=False,
        show_summary=True,
        total_teams=total_teams,
        matching_ids=matching_ids,
        conf_counts=conf_counts
    )

if __name__ == "__main__":
    app.run(debug=True)
