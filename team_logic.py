def split_into_teams(players):
    """
    players: list of dicts with keys:
        id, name, position, skill
    Returns: (teamA, teamB)
    Each team is a dict:
        {
          "players": [player dicts],
          "total_skill": int,
          "captain": player dict | None
        }
    """

    # Separate goalkeepers and others
    goalkeepers = [p for p in players if p["position"] == "GK"]
    others = [p for p in players if p["position"] != "GK"]

    teamA = {"players": [], "total_skill": 0}
    teamB = {"players": [], "total_skill": 0}

    # ---- Assign GKs first ----
    goalkeepers.sort(key=lambda p: p["skill"], reverse=True)

    if len(goalkeepers) >= 2:
        # Best GK → A
        gkA = goalkeepers[0]
        teamA["players"].append(gkA)
        teamA["total_skill"] += gkA["skill"]

        # Second best GK → B
        gkB = goalkeepers[1]
        teamB["players"].append(gkB)
        teamB["total_skill"] += gkB["skill"]

        # Extra GKs (if any) → team with lower skill
        for gk in goalkeepers[2:]:
            if teamA["total_skill"] <= teamB["total_skill"]:
                teamA["players"].append(gk)
                teamA["total_skill"] += gk["skill"]
            else:
                teamB["players"].append(gk)
                teamB["total_skill"] += gk["skill"]

    elif len(goalkeepers) == 1:
        # Only one GK → give to Team A
        gk = goalkeepers[0]
        teamA["players"].append(gk)
        teamA["total_skill"] += gk["skill"]
        # Team B will get more DEF from "others"
    # If 0 GKs, nothing special, just continue

    # ---- Helper to check GK presence ----
    def has_gk(team):
        return any(p["position"] == "GK" for p in team["players"])

    # ---- Assign remaining players (DEF/MID/FWD) ----
    others.sort(key=lambda p: p["skill"], reverse=True)

    for p in others:
        # If only one team has GK, and this player is DEF,
        # prefer giving DEF to team without GK
        if has_gk(teamA) != has_gk(teamB) and p["position"] == "DEF":
            if not has_gk(teamA):
                preferred = teamA
                other = teamB
            else:
                preferred = teamB
                other = teamA

            # keep team sizes within 1 player difference
            if len(preferred["players"]) <= len(other["players"]):
                preferred["players"].append(p)
                preferred["total_skill"] += p["skill"]
            else:
                other["players"].append(p)
                other["total_skill"] += p["skill"]

        else:
            # Normal balancing: first keep size similar, then balance skill
            if len(teamA["players"]) < len(teamB["players"]):
                teamA["players"].append(p)
                teamA["total_skill"] += p["skill"]
            elif len(teamB["players"]) < len(teamA["players"]):
                teamB["players"].append(p)
                teamB["total_skill"] += p["skill"]
            else:
                if teamA["total_skill"] <= teamB["total_skill"]:
                    teamA["players"].append(p)
                    teamA["total_skill"] += p["skill"]
                else:
                    teamB["players"].append(p)
                    teamB["total_skill"] += p["skill"]

    # ---- Assign captains (highest skill in each team) ----
    if teamA["players"]:
        teamA["captain"] = max(teamA["players"], key=lambda p: p["skill"])
    else:
        teamA["captain"] = None

    if teamB["players"]:
        teamB["captain"] = max(teamB["players"], key=lambda p: p["skill"])
    else:
        teamB["captain"] = None

    return teamA, teamB
