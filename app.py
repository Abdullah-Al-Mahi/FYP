from flask import Flask
from flask import render_template
from flask import request
from flask import session
from flask import redirect
from flask import flash

import sqlite3

from werkzeug.security import generate_password_hash
from werkzeug.security import check_password_hash


app = Flask(__name__)
app.secret_key = "sarms_secret_key"

# This helper makes 'current_user' available in all HTML files
@app.context_processor
def inject_user():
    user = None
    if "user_id" in session:
        # A simple object to act like current_user
        user = type('User', (object,), {'is_authenticated': True})()
    return dict(current_user=user)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        conn = sqlite3.connect("database/sarms.db")
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO users
        (name,email,password,role)
        VALUES
        (?,?,?,?)
        """,
        (
            name,
            email,
            hashed_password,
            "reviewer"
        ))


       
        conn.commit()
        conn.close()

        # Render your new success template instead of raw HTML
        return render_template("register_success.html")


    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("database/sarms.db")

        conn.row_factory = sqlite3.Row

        cursor = conn.cursor()

        cursor.execute("""
        SELECT *
        FROM users
        WHERE email = ?
        """,
        (email,)
        )

        user = cursor.fetchone()

        conn.close()

        if user:

            if check_password_hash(
                user["password"],
                password
            ):

                session["user_id"] = user["id"]

                session["name"] = user["name"]

                return redirect("/dashboard")

        return """
        <h2>Invalid Login</h2>
        <a href='/login'>Try Again</a>
        """

    return render_template("login.html")
@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:

        return redirect("/login")

    return render_template(
        "dashboard.html",
        name=session["name"]
    )

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out successfully.", "info") # Trigger the message
    return redirect("/")

@app.route("/submit", methods=["GET", "POST"])
def submit():
    # Ensure only logged-in users can submit
    if "user_id" not in session:
        return redirect("/login")

    if request.method == "POST":
        # We will handle file/data processing here later
        # For now, let's just return a placeholder or redirect to dashboard
        return "Submission received! (Logic coming soon)"
        
    return render_template("submit.html")



@app.route("/profile", methods=["GET", "POST"])
def profile():

    if request.method == "POST":

        research_areas = request.form["research_areas"]
        expertise_keywords = request.form["expertise_keywords"]
        biography = request.form["biography"]

        conn = sqlite3.connect("database/sarms.db")
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO reviewer_profiles
        (
            user_id,
            research_areas,
            expertise_keywords,
            biography
        )
        VALUES
        (?,?,?,?)
        """,
        (
        session["user_id"],
        research_areas,
        expertise_keywords,
        biography
        ))
        
        

        conn.commit()
        conn.close()

        return """
        <h2>Profile Saved Successfully</h2>
        <a href='/profile'>Back</a>
        """

    return render_template("profile.html")


if __name__ == "__main__":
    
    app.run(host='0.0.0.0', port=5000, debug=True)
