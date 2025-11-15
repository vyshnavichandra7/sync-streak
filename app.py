from flask import Flask, render_template, request, redirect, session, url_for
import json, os, random

app = Flask(__name__)
app.secret_key = "sync_streak_2025"

DB_FILE = "database.json"

# -----------------------------
# Database Helpers
# -----------------------------
def load_db():
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, "w") as f:
            json.dump({"users": {}, "teams": {}}, f)
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save_db(db):
    with open(DB_FILE, "w") as f:
        json.dump(db, f, indent=4)

# -----------------------------
# ROUTES
# -----------------------------
@app.route("/")
def splash():
    return render_template("splash.html")

# -----------------------------
# REGISTER + AVATAR
# -----------------------------
@app.route("/register")
def register():
    return render_template("register.html")

@app.route("/save_user", methods=["POST"])
def save_user():
    name = request.form["name"]
    age = request.form["age"]
    phone = request.form["phone"]
    avatar = request.form["avatar"]

    session["username"] = name

    db = load_db()
    db["users"][name] = {
        "name": name,
        "age": age,
        "phone": phone,
        "avatar": avatar,
        "habit": None,
        "reason": None
    }
    save_db(db)

    return redirect("/habit")

# -----------------------------
# HABIT SELECTION
# -----------------------------
@app.route("/habit")
def habit():
    return render_template("habit_select.html")

@app.route("/save_habit", methods=["POST"])
def save_habit():
    selected = request.form.get("habit")
    custom = request.form.get("custom_habit")

    habit = custom if custom else selected
    session["habit"] = habit

    return redirect(f"/habit_description?habit={habit}")

# -----------------------------
# HABIT DESCRIPTION + REASON
# -----------------------------
HABIT_INFO = {
    "Reading": "Reading sharpens your focus, boosts vocabulary, and unlocks new ideas. 📚",
    "Meditation": "Meditation improves calmness, reduces stress, and increases mental clarity. 💡",
    "Fitness": "Regular exercise gives energy, improves posture, and boosts confidence. 💪",
    "Healthy Swap": "Replace junk food with healthier alternatives for long-term well-being. 🥗",
    "Brain Spark": "Daily brain exercises improve memory, sharpness, and creativity. 🧠",
    "1% Skill Upgrade": "Small daily skill learning compounds into big results. 🎯",
    "Micro Wins": "Small daily wins build momentum and long-term discipline. 📈",
}

@app.route("/habit_description")
def habit_description():
    habit = request.args.get("habit")
    desc = HABIT_INFO.get(habit, "A powerful habit to upgrade your lifestyle.")
    return render_template("habit_description.html", habit=habit, description=desc)

@app.route("/save_reason", methods=["POST"])
def save_reason():
    reason = request.form["reason"]
    habit = request.form["habit"]
    username = session.get("username")

    db = load_db()
    db["users"][username]["habit"] = habit
    db["users"][username]["reason"] = reason
    save_db(db)

    return redirect("/team_select")

# -----------------------------
# TEAM PAGES
# -----------------------------
@app.route("/team_select")
def team_select():
    return render_template("team_select.html")

@app.route("/create_team", methods=["GET", "POST"])
def create_team():
    if request.method == "POST":
        tname = request.form["team_name"]
        uname = session["username"]

        db = load_db()
        db["teams"][tname] = {
            "members": [uname],
            "progress": {uname: 0},
            "streak": 0,
            "habit": db["users"][uname]["habit"]
        }

        session["team"] = tname
        save_db(db)

        return redirect(f"/created/{tname}")

    return render_template("create_team.html")

@app.route("/created/<team>")
def created(team):
    share_link = request.host_url + "join_team/" + team
    return render_template("created_team.html", team=team, link=share_link)

@app.route("/join_team/<team>")
def join_team_link(team):
    return render_template("join_team.html", direct_team=team)

@app.route("/join_team", methods=["POST"])
def join_team():
    tname = request.form["team_name"]
    uname = session["username"]

    db = load_db()

    if tname not in db["teams"]:
        return "Team not found!"

    # must match habit
    user_habit = db["users"][uname]["habit"]
    team_habit = db["teams"][tname]["habit"]

    if user_habit != team_habit:
        return f"You can only join teams with the same habit: {team_habit}"

    # add member
    db["teams"][tname]["members"].append(uname)
    db["teams"][tname]["progress"][uname] = 0
    session["team"] = tname

    save_db(db)
    return redirect("/dashboard")

# -----------------------------
# AUTO-MATCH SAME HABIT ONLY
# -----------------------------
@app.route("/auto_team")
def auto_team():
    username = session["username"]

    db = load_db()
    user_habit = db["users"][username]["habit"]

    # Try to join an existing team with SAME habit and space
    for tname, tdata in db["teams"].items():
        if tdata["habit"] == user_habit and len(tdata["members"]) < 5:
            tdata["members"].append(username)
            tdata["progress"][username] = 0
            session["team"] = tname
            save_db(db)
            return redirect("/dashboard")

    # Otherwise create new team
    new_team = "Team" + str(random.randint(1000, 9999))
    db["teams"][new_team] = {
        "members": [username],
        "progress": {username: 0},
        "streak": 0,
        "habit": user_habit
    }

    session["team"] = new_team
    save_db(db)
    return redirect("/dashboard")

# -----------------------------
# DASHBOARD
# -----------------------------
@app.route("/dashboard")
def dashboard():
    team = session.get("team")
    db = load_db()
    data = db["teams"][team]
    return render_template("dashboard.html", team=team, data=data, users=db["users"])


@app.route("/update_progress", methods=["POST"])
def update_progress():
    username = session["username"]
    team = session["team"]

    db = load_db()
    prog = db["teams"][team]["progress"]

    if prog[username] < 100:
        prog[username] += 20

    if all(v == 100 for v in prog.values()):
        db["teams"][team]["streak"] += 1
        for m in prog:
            prog[m] = 0

    save_db(db)
    return redirect("/dashboard")

# -----------------------------
# ICEBREAKER
# -----------------------------
ICE_Q = [
    "📚 A book that changed your life?",
    "💡 One idea you want to explore?",
    "🎯 What's your biggest goal this week?",
    "📈 Something new you learned today?",
    "⏳ If you had 1 more hour daily, what would you do?"
]

@app.route("/icebreaker")
def icebreaker():
    q = random.choice(ICE_Q)
    return render_template("icebreakers.html", question=q)

# -----------------------------
# RUN
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)

