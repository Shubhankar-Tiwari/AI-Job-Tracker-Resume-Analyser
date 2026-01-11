from flask import Flask, render_template, request, redirect, session, flash, jsonify
import pdfplumber, re
from database import init_db, get_db
from auth import register_user, login_user
from model import jd_resume_similarity

app = Flask(__name__)
app.secret_key = "super-secret-key"
init_db()

SKILLS = [
    "python","java","c++","sql","flask",
    "machine learning","data structures","algorithms",
    "html","css","javascript"
]

ROLE_SKILLS = {
    "Backend": ["python","sql","data structures","algorithms","flask"],
    "Frontend": ["html","css","javascript"],
    "ML": ["python","machine learning"]
}

def extract_text(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text.lower()

def extract_skills(text):
    return [s for s in SKILLS if re.search(rf"\b{s}\b", text)]

@app.route("/", methods=["GET","POST"])
def login():
    if "user" in session:
        return redirect("/dashboard")

    if request.method == "POST":
        user_id = login_user(
            request.form["email"],
            request.form["password"]
        )
        if user_id:
            session["user"] = user_id
            return redirect("/dashboard")
        flash("Invalid email or password", "error")

    return render_template("login.html")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        try:
            register_user(
                request.form["email"],
                request.form["password"]
            )
            flash("Account created. Login now.", "success")
            return redirect("/")
        except:
            flash("Email already exists.", "error")

    return render_template("register.html")

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")

    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, company, role, status, event_date
        FROM jobs
        WHERE user_id=?
        ORDER BY event_date
    """, (session["user"],))
    jobs = cur.fetchall()

    cur.execute("""
        SELECT status, COUNT(*)
        FROM jobs
        WHERE user_id=?
        GROUP BY status
    """, (session["user"],))
    stats = cur.fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        jobs=jobs,
        stats=stats
    )


@app.route("/analyze", methods=["POST"])
def analyze():
    resume = request.files["resume"]
    jd = request.form["jd"]
    role = request.form["role"]

    text = extract_text(resume)
    skills = extract_skills(text)
    match = jd_resume_similarity(text, jd)

    role_score = sum(10 for s in skills if s in ROLE_SKILLS[role])
    final_score = min(role_score + match/2, 100)

    return jsonify({
        "skills": skills,
        "jd_match": match,
        "final_score": round(final_score, 2)
    })

@app.route("/add_job", methods=["POST"])
def add_job():
    data = request.json

    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO jobs (user_id, company, role, status, event_date)
        VALUES (?, ?, ?, ?, ?)
    """, (
        session["user"],
        data["company"],
        data["role"],
        data["status"],
        data["date"]
    ))

    conn.commit()
    conn.close()

    return jsonify({"success": True})

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
