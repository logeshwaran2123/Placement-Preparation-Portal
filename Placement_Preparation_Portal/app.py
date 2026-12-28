from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from functools import wraps
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-secret-key-before-deployment"
DB = Path(__file__).with_name("portal.db")

QUIZZES = {
    "Aptitude": [
        ("A train travels 120 km in 2 hours. Average speed?", ["40 km/h","50 km/h","60 km/h","70 km/h"], 2),
        ("What is 25% of 240?", ["40","50","60","80"], 2),
        ("Next number: 2, 4, 8, 16, __", ["18","24","30","32"], 3),
        ("10% discount on ₹500 gives what price?", ["₹400","₹450","₹475","₹490"], 1),
        ("5 workers finish a task in 6 days. Worker-days?", ["11","25","30","35"], 2)
    ],
    "Technical": [
        ("Which SQL command retrieves data?", ["GET","SELECT","FETCH ALL","OPEN"], 1),
        ("Which data structure follows FIFO?", ["Stack","Tree","Queue","Graph"], 2),
        ("Which HTML tag creates a hyperlink?", ["<link>","<a>","<href>","<url>"], 1),
        ("Which Python keyword defines a function?", ["func","define","def","function"], 2),
        ("What does CSS stand for?", ["Computer Style Sheets","Cascading Style Sheets","Creative Style System","Colorful Style Sheets"], 1)
    ]
}
INTERVIEW = [
    ("Tell me about yourself.", "Introduce your education, skills, project experience and career goal."),
    ("What are your strengths?", "Share two or three genuine strengths and a short example."),
    ("Explain your project.", "Explain the problem, your solution, technologies and your contribution."),
    ("Why should we hire you?", "Connect your skills, willingness to learn and teamwork to the role."),
    ("Where do you see yourself in five years?", "Talk about growing your skills and taking more responsibility.")
]

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with db() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL, password TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS results(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, category TEXT NOT NULL, score INTEGER NOT NULL, total INTEGER NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
        """)

def required_login(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in first.", "info")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 6:
            flash("Enter all details. Password must contain at least 6 characters.", "danger")
        else:
            try:
                with db() as con:
                    con.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",
                                (name, email, generate_password_hash(password)))
                flash("Account created. Please log in.", "success")
                return redirect(url_for("login"))
            except sqlite3.IntegrityError:
                flash("This email is already registered.", "danger")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        with db() as con:
            user = con.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"], session["name"] = user["id"], user["name"]
            return redirect(url_for("dashboard"))
        flash("Incorrect email or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/dashboard")
@required_login
def dashboard():
    with db() as con:
        results = con.execute("SELECT * FROM results WHERE user_id=? ORDER BY id DESC LIMIT 8", (session["user_id"],)).fetchall()
        summary = con.execute("SELECT COUNT(*) attempts, COALESCE(SUM(score),0) points FROM results WHERE user_id=?", (session["user_id"],)).fetchone()
    return render_template("dashboard.html", results=results, summary=summary)

@app.route("/quiz/<category>", methods=["GET", "POST"])
@required_login
def quiz(category):
    if category not in QUIZZES:
        return redirect(url_for("dashboard"))
    questions = QUIZZES[category]
    if request.method == "POST":
        score = sum(1 for i, q in enumerate(questions) if request.form.get("q"+str(i)) == str(q[2]))
        with db() as con:
            con.execute("INSERT INTO results(user_id,category,score,total) VALUES(?,?,?,?)",
                        (session["user_id"], category, score, len(questions)))
        return render_template("result.html", category=category, score=score, total=len(questions))
    return render_template("quiz.html", category=category, questions=questions)

@app.route("/interview")
@required_login
def interview():
    return render_template("interview.html", questions=INTERVIEW)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
