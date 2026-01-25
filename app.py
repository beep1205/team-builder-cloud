import os
import psycopg2
from flask import Flask, render_template, request, redirect, url_for
from team_logic import split_into_teams

app = Flask(__name__)


# -------------------------------------------------
# DATABASE CONNECTION (Railway compatible)
# -------------------------------------------------

def get_db_connection():
    return psycopg2.connect(
        os.environ["DATABASE_URL"]
    )

# -------------------------------------------------
# OPTIONAL: AUTO-INIT DATABASE (SAFE)
# -------------------------------------------------

def init_db():
    con = get_db_connection()
    cur = con.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS players (
            id SERIAL PRIMARY KEY,
            name TEXT NOT NULL,
            position TEXT NOT NULL,
            skill INTEGER NOT NULL CHECK (skill BETWEEN 1 AND 100),
            leadership INTEGER NOT NULL DEFAULT 5 CHECK (leadership BETWEEN 1 AND 10)
        )
    """)

    con.commit()
    con.close()

# Run once when app starts
init_db()

# -------------------------------------------------
# HOME
# -------------------------------------------------

@app.route("/")
def home():
    return render_template("home.html")

# -------------------------------------------------
# CREATE + VIEW PLAYERS
# -------------------------------------------------

@app.route("/players", methods=["GET", "POST"])
def players():
    con = get_db_connection()
    cur = con.cursor()

    if request.method == "POST":
        name = request.form["name"]
        position = request.form["position"]
        skill = int(request.form["skill"])
        leadership = int(request.form["leadership"])

        cur.execute("""
            INSERT INTO players (name, position, skill, leadership)
            VALUES (%s, %s, %s, %s)
        """, (name, position, skill, leadership))

        con.commit()

    cur.execute("""
        SELECT id, name, position, skill, leadership
        FROM players
        ORDER BY name
    """)
    rows = cur.fetchall()
    con.close()

    players_list = []
    for r in rows:
        players_list.append({
            "id": r[0],
            "name": r[1],
            "position": r[2],
            "skill": r[3],
            "leadership": r[4]
        })

    return render_template("players.html", players=players_list)

# -------------------------------------------------
# EDIT PLAYER
# -------------------------------------------------

@app.route("/players/<int:player_id>/edit")
def edit_player(player_id):
    con = get_db_connection()
    cur = con.cursor()

    cur.execute("""
        SELECT id, name, position, skill, leadership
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
        "skill": row[3],
        "leadership": row[4]
    }

    return render_template("edit_player.html", player=player)

@app.route("/players/<int:player_id>/update", methods=["POST"])
def update_player(player_id):
    name = request.form["name"]
    position = request.form["position"]
    skill = int(request.form["skill"])
    leadership = int(request.form["leadership"])

    con = get_db_connection()
    cur = con.cursor()

    cur.execute("""
        UPDATE players
        SET name=%s, position=%s, skill=%s, leadership=%s
        WHERE id=%s
    """, (name, position, skill, leadership, player_id))

    con.commit()
    con.close()

    return redirect(url_for("players"))

# -------------------------------------------------
# DELETE PLAYER
# -------------------------------------------------

@app.route("/players/<int:player_id>/delete", methods=["POST"])
def delete_player(player_id):
    con = get_db_connection()
    cur = con.cursor()

    cur.execute("DELETE FROM players WHERE id = %s", (player_id,))
    con.commit()
    con.close()

    return redirect(url_for("players"))

# -------------------------------------------------
# ATTENDANCE
# -------------------------------------------------

@app.route("/attendance")
def attendance():
    con = get_db_connection()
    cur = con.cursor()

    cur.execute("""
        SELECT id, name, position, skill, leadership
        FROM players
        ORDER BY name
    """)
    rows = cur.fetchall()
    con.close()

    players_list = []
    for r in rows:
        players_list.append({
            "id": r[0],
            "name": r[1],
            "position": r[2],
            "skill": r[3],
            "leadership": r[4]
        })

    return render_template("attendance.html", players=players_list)

# -------------------------------------------------
# TEAM GENERATION
# -------------------------------------------------

@app.route("/generate_teams", methods=["POST"])
def generate_teams():
    selected_ids = request.form.getlist("players")

    if len(selected_ids) < 2:
        return redirect(url_for("attendance"))

    con = get_db_connection()
    cur = con.cursor()

    cur.execute("""
        SELECT id, name, position, skill, leadership
        FROM players
        WHERE id = ANY(%s)
    """, (selected_ids,))

    rows = cur.fetchall()
    con.close()

    players = []
    for r in rows:
        players.append({
            "id": r[0],
            "name": r[1],
            "position": r[2],
            "skill": r[3],
            "leadership": r[4]
        })

    teamA, teamB, captainA, captainB = split_into_teams(players)

    return render_template(
        "teams.html",
        teamA=teamA,
        teamB=teamB,
        captainA=captainA,
        captainB=captainB
    )

# -------------------------------------------------
# RUN (LOCAL ONLY)
# -------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
