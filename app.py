import os
import psycopg2
from flask import Flask, render_template, request, redirect, url_for
from team_logic import split_into_teams

app = Flask(__name__)

# --------------------------------------------------
# DATABASE CONFIG (FROM ENV VARIABLES)
# --------------------------------------------------
# These will be provided by Render (or locally via env vars)

DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_NAME = os.environ.get("DB_NAME", "team_builder")
DB_USER = os.environ.get("DB_USER", "postgres")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "password")
DB_PORT = os.environ.get("DB_PORT", "5432")


def get_db_connection():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        port=DB_PORT
    )

# --------------------------------------------------
# HOME
# --------------------------------------------------

@app.route("/")
def home():
    return render_template("home.html")

# --------------------------------------------------
# CREATE + VIEW PLAYERS
# --------------------------------------------------

@app.route("/players", methods=["GET", "POST"])
def players():
    con = get_db_connection()
    cur = con.cursor()

    if request.method == "POST":
        name = request.form["name"].strip()
        position = request.form["position"].strip().upper()
        skill = int(request.form["skill"])

        cur.execute("""
            INSERT INTO players (name, position, skill)
            VALUES (%s, %s, %s)
        """, (name, position, skill))

        con.commit()

    cur.execute("""
        SELECT id, name, position, skill
        FROM players
        ORDER BY name
    """)
    rows = cur.fetchall()
    con.close()

    players_list = [{
        "id": r[0],
        "name": r[1],
        "position": r[2],
        "skill": r[3]
    } for r in rows]

    return render_template("players.html", players=players_list)

# --------------------------------------------------
# EDIT PLAYER
# --------------------------------------------------

@app.route("/players/<int:player_id>/edit")
def edit_player(player_id):
    con = get_db_connection()
    cur = con.cursor()

    cur.execute("""
        SELECT id, name, position, skill
        FROM players
        WHERE id = %s
    """, (player_id,))
    row = cur.fetchone()
    con.close()

    if not row:
        return "Player not found", 404

    player = {
        "id": row[0],
        "name": row[1],
        "position": row[2],
        "skill": row[3]
    }

    return render_template("edit_player.html", player=player)

# --------------------------------------------------
# UPDATE PLAYER
# --------------------------------------------------

@app.route("/players/<int:player_id>/update", methods=["POST"])
def update_player(player_id):
    name = request.form["name"].strip()
    position = request.form["position"].strip().upper()
    skill = int(request.form["skill"])

    con = get_db_connection()
    cur = con.cursor()

    cur.execute("""
        UPDATE players
        SET name = %s, position = %s, skill = %s
        WHERE id = %s
    """, (name, position, skill, player_id))

    con.commit()
    con.close()

    return redirect(url_for("players"))

# --------------------------------------------------
# DELETE PLAYER
# --------------------------------------------------

@app.route("/players/<int:player_id>/delete", methods=["POST"])
def delete_player(player_id):
    con = get_db_connection()
    cur = con.cursor()

    cur.execute("""
        DELETE FROM players
        WHERE id = %s
    """, (player_id,))

    con.commit()
    con.close()

    return redirect(url_for("players"))

# --------------------------------------------------
# ATTENDANCE
# --------------------------------------------------

@app.route("/attendance")
def attendance():
    con = get_db_connection()
    cur = con.cursor()

    cur.execute("""
        SELECT id, name, position, skill
        FROM players
        ORDER BY name
    """)
    rows = cur.fetchall()
    con.close()

    players_list = [{
        "id": r[0],
        "name": r[1],
        "position": r[2],
        "skill": r[3]
    } for r in rows]

    return render_template("attendance.html", players=players_list)

# --------------------------------------------------
# TEAM GENERATION
# --------------------------------------------------

@app.route("/generate_teams", methods=["POST"])
def generate_teams():
    selected_ids = request.form.getlist("players")

    if not selected_ids:
        return "No players selected", 400

    con = get_db_connection()
    cur = con.cursor()

    placeholders = ",".join(["%s"] * len(selected_ids))

    query = f"""
        SELECT id, name, position, skill
        FROM players
        WHERE id IN ({placeholders})
    """

    cur.execute(query, selected_ids)
    rows = cur.fetchall()
    con.close()

    players = [{
        "id": r[0],
        "name": r[1],
        "position": r[2],
        "skill": r[3]
    } for r in rows]

    teamA, teamB = split_into_teams(players)

    return render_template("teams.html", teamA=teamA, teamB=teamB)

# --------------------------------------------------
# RUN APP (LOCAL ONLY)
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
