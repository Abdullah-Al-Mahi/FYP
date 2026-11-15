import csv
import io
import os
import sqlite3
from datetime import datetime
from xml.sax.saxutils import escape

from docx import Document
from docx.shared import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
from functools import wraps

from flask import Flask, render_template, request, session, redirect, flash, Response
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

from backend.matching import run_matching

app = Flask(__name__)
# Preserve the existing development session key by default.
# For deployment, set SARMS_SECRET_KEY in the environment.
app.secret_key = os.environ.get("SARMS_SECRET_KEY", "sarms_secret_key")

DB_PATH = "database/sarms.db"
UPLOAD_FOLDER = "static/uploads"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'reviewer'
        );
        CREATE TABLE IF NOT EXISTS reviewer_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL UNIQUE,
            research_areas TEXT,
            expertise_keywords TEXT,
            biography TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            abstract TEXT NOT NULL,
            keywords TEXT NOT NULL,
            submission_date TEXT
        );
        CREATE TABLE IF NOT EXISTS assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            article_id INTEGER NOT NULL,
            reviewer_id INTEGER NOT NULL,
            similarity_score REAL,
            status TEXT NOT NULL DEFAULT 'pending',
            assigned_on TEXT,
            FOREIGN KEY (article_id) REFERENCES articles(id),
            FOREIGN KEY (reviewer_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action TEXT NOT NULL,
            article_id INTEGER,
            reviewer_id INTEGER,
            performed_by TEXT,
            similarity_score REAL,
            note TEXT,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (article_id) REFERENCES articles(id),
            FOREIGN KEY (reviewer_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS config (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
        INSERT OR IGNORE INTO config (key, value) VALUES ('threshold', '0.25');
        CREATE TABLE IF NOT EXISTS user_personal_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL UNIQUE,
            institution TEXT,
            department TEXT,
            position TEXT,
            phone TEXT,
            website TEXT,
            orcid TEXT,
            photo TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
        """)
        conn.commit()
    finally:
        conn.close()


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def log_audit(action, article_id=None, reviewer_id=None,
              performed_by=None, similarity_score=None, note=None):
    conn = get_db()
    try:
        conn.execute("""
            INSERT INTO audit_logs
            (action, article_id, reviewer_id, performed_by,
             similarity_score, note, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (action, article_id, reviewer_id, performed_by,
              similarity_score, note, datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
    finally:
        conn.close()


@app.context_processor
def inject_user():
    user_obj = None
    if "user_id" in session:
        conn = get_db()
        try:
            row = conn.execute(
                "SELECT * FROM users WHERE id = ?", (session["user_id"],)
            ).fetchone()
        finally:
            conn.close()
        if row:
            user_obj = type("User", (), {
                "is_authenticated": True,
                "id": row["id"],
                "name": row["name"],
                "role": row["role"],
            })()
    return dict(current_user=user_obj, request=request)


def require_login(role=None):
    if "user_id" not in session:
        return redirect("/login")
    if role and session.get("role") != role:
        flash("Access denied.", "danger")
        if session.get("role") == "admin":
            return redirect("/admin/dashboard")
        return redirect("/dashboard")
    return None


@app.route("/")
def home():
    if "user_id" in session:
        if session.get("role") == "admin":
            return redirect("/admin/dashboard")
        return redirect("/dashboard")
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("Please complete all registration fields.", "danger")
            return render_template("register.html")
        conn = get_db()
        try:
            existing = conn.execute(
                "SELECT id FROM users WHERE email = ?", (email,)
            ).fetchone()
            if existing:
                flash("An account with that email already exists.", "warning")
                return render_template("register.html")
            conn.execute("""
                INSERT INTO users (name, email, password, role)
                VALUES (?, ?, ?, 'reviewer')
            """, (name, email, generate_password_hash(password)))
            conn.commit()
        finally:
            conn.close()
        return render_template("register_success.html")
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role_hint = request.form.get("role_hint", "reviewer")

        conn = get_db()
        try:
            user = conn.execute(
                "SELECT * FROM users WHERE email = ?", (email,)
            ).fetchone()
        finally:
            conn.close()

        if user and check_password_hash(user["password"], password):
            if role_hint == "admin" and user["role"] != "admin":
                flash("This account is not an admin account.", "danger")
                return render_template("login.html")
            if role_hint == "reviewer" and user["role"] == "admin":
                flash("Please use the Admin toggle to sign in as administrator.", "warning")
                return render_template("login.html")

            session.clear()
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            flash(f"Welcome back, {user['name']}!", "info")
            if user["role"] == "admin":
                return redirect("/admin/dashboard")
            return redirect("/dashboard")

        flash("Invalid email or password. Please try again.", "danger")
        return render_template("login.html")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect("/")


@app.route("/dashboard")
def dashboard():
    err = require_login("reviewer")
    if err:
        return err

    conn = get_db()
    user_id = session["user_id"]
    try:
        assignments = conn.execute("""
            SELECT a.title, asgn.similarity_score, asgn.assigned_on
            FROM assignments asgn
            JOIN articles a ON asgn.article_id = a.id
            WHERE asgn.reviewer_id = ? AND asgn.status = 'confirmed'
            ORDER BY asgn.assigned_on DESC
        """, (user_id,)).fetchall()
        profile = conn.execute(
            "SELECT * FROM reviewer_profiles WHERE user_id = ?", (user_id,)
        ).fetchone()
    finally:
        conn.close()

    profile_complete = False
    profile_pct = 0
    if profile:
        fields = [profile["research_areas"], profile["expertise_keywords"]]
        filled = sum(1 for f in fields if f and f.strip())
        profile_pct = int((filled / len(fields)) * 100)
        profile_complete = filled == len(fields)

    return render_template(
        "dashboard.html",
        name=session["name"],
        assignments=assignments,
        assigned_count=len(assignments),
        completed_count=0,
        profile_complete=profile_complete,
        profile_pct=profile_pct,
    )


@app.route("/my-profile", methods=["GET", "POST"])
def my_profile():
    err = require_login("reviewer")
    if err:
        return err
    user_id = session["user_id"]

    if request.method == "POST":
        institution = request.form.get("institution", "").strip()
        department = request.form.get("department", "").strip()
        position = request.form.get("position", "").strip()
        phone = request.form.get("phone", "").strip()
        website = request.form.get("website", "").strip()
        orcid = request.form.get("orcid", "").strip()

        photo_filename = None
        if "photo" in request.files:
            file = request.files["photo"]
            if file and file.filename != "" and allowed_file(file.filename):
                os.makedirs(UPLOAD_FOLDER, exist_ok=True)
                ext = file.filename.rsplit(".", 1)[1].lower()
                photo_filename = f"user_{user_id}.{ext}"
                file.save(os.path.join(UPLOAD_FOLDER, photo_filename))

        conn = get_db()
        try:
            existing = conn.execute(
                "SELECT id FROM user_personal_profiles WHERE user_id = ?", (user_id,)
            ).fetchone()
            if existing:
                if photo_filename:
                    conn.execute("""
                        UPDATE user_personal_profiles
                        SET institution=?, department=?, position=?, phone=?,
                            website=?, orcid=?, photo=?
                        WHERE user_id=?
                    """, (institution, department, position, phone,
                          website, orcid, photo_filename, user_id))
                else:
                    conn.execute("""
                        UPDATE user_personal_profiles
                        SET institution=?, department=?, position=?, phone=?,
                            website=?, orcid=?
                        WHERE user_id=?
                    """, (institution, department, position, phone,
                          website, orcid, user_id))
            else:
                conn.execute("""
                    INSERT INTO user_personal_profiles
                    (user_id, institution, department, position, phone, website, orcid, photo)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (user_id, institution, department, position,
                      phone, website, orcid, photo_filename))
            conn.commit()
        finally:
            conn.close()
        flash("Personal profile updated successfully.", "info")
        return redirect("/my-profile")

    conn = get_db()
    try:
        user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        personal = conn.execute(
            "SELECT * FROM user_personal_profiles WHERE user_id = ?", (user_id,)
        ).fetchone()
    finally:
        conn.close()
    return render_template("my_profile.html", user=user, personal=personal)


@app.route("/expertise", methods=["GET", "POST"])
def expertise():
    err = require_login("reviewer")
    if err:
        return err
    user_id = session["user_id"]

    if request.method == "POST":
        research_areas = request.form.get("research_areas", "").strip()
        expertise_keywords = request.form.get("expertise_keywords", "").strip()
        biography = request.form.get("biography", "").strip()

        conn = get_db()
        try:
            existing = conn.execute(
                "SELECT id FROM reviewer_profiles WHERE user_id = ?", (user_id,)
            ).fetchone()
            if existing:
                conn.execute("""
                    UPDATE reviewer_profiles
                    SET research_areas=?, expertise_keywords=?, biography=?
                    WHERE user_id=?
                """, (research_areas, expertise_keywords, biography, user_id))
            else:
                conn.execute("""
                    INSERT INTO reviewer_profiles
                    (user_id, research_areas, expertise_keywords, biography)
                    VALUES (?, ?, ?, ?)
                """, (user_id, research_areas, expertise_keywords, biography))
            conn.commit()
        finally:
            conn.close()
        log_audit("profile-update", performed_by=session["name"])
        flash("Research expertise updated successfully.", "info")
        return redirect("/expertise")

    conn = get_db()
    try:
        profile_data = conn.execute(
            "SELECT * FROM reviewer_profiles WHERE user_id = ?", (user_id,)
        ).fetchone()
    finally:
        conn.close()
    return render_template("expertise.html", profile=profile_data)


@app.route("/profile")
def profile():
    return redirect("/expertise")


@app.route("/submit", methods=["GET", "POST"])
def submit():
    err = require_login("reviewer")
    if err:
        return err

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        abstract = request.form.get("abstract", "").strip()
        keywords = request.form.get("keywords", "").strip()

        if not title or not abstract or not keywords:
            flash("Please complete all article fields.", "danger")
            return render_template("submit.html", title=title, abstract=abstract, keywords=keywords)

        word_count = len(abstract.split())
        if word_count > 300:
            flash(f"Abstract is too long ({word_count} words). Maximum is 300 words.", "danger")
            return render_template("submit.html", title=title, abstract=abstract, keywords=keywords)

        keyword_list = [k.strip() for k in keywords.split(",") if k.strip()]
        if len(keyword_list) > 10:
            flash(f"Too many keywords ({len(keyword_list)}). Maximum is 10.", "danger")
            return render_template("submit.html", title=title, abstract=abstract, keywords=keywords)

        conn = get_db()
        try:
            conn.execute("""
                INSERT INTO articles (title, abstract, keywords, submission_date)
                VALUES (?, ?, ?, ?)
            """, (title, abstract, keywords, datetime.utcnow().strftime("%Y-%m-%d")))
            conn.commit()
        finally:
            conn.close()
        log_audit("article-submitted", performed_by=session["name"],
                  note=f"Article: {title[:60]}")
        flash("Article submitted successfully!", "info")
        return redirect("/submit/success")

    return render_template("submit.html", title="", abstract="", keywords="")


@app.route("/submit/success")
def submit_success():
    err = require_login("reviewer")
    if err:
        return err
    return render_template("submit_success.html")


@app.route("/admin/dashboard")
def admin_dashboard():
    err = require_login("admin")
    if err:
        return err

    conn = get_db()
    try:
        articles = conn.execute("SELECT * FROM articles ORDER BY id DESC").fetchall()
        total_reviewers = conn.execute(
            "SELECT COUNT(*) FROM users WHERE role='reviewer'"
        ).fetchone()[0]
        pending_count = conn.execute(
            "SELECT COUNT(*) FROM assignments WHERE status='pending'"
        ).fetchone()[0]
        confirmed_count = conn.execute(
            "SELECT COUNT(*) FROM assignments WHERE status='confirmed'"
        ).fetchone()[0]
        threshold_row = conn.execute(
            "SELECT value FROM config WHERE key='threshold'"
        ).fetchone()

        threshold = float(threshold_row["value"]) if threshold_row else 0.25
        articles_list = []
        for a in articles:
            d = dict(a)
            asgn = conn.execute(
                "SELECT 1 FROM assignments WHERE article_id=? AND status='confirmed' LIMIT 1",
                (a["id"],)
            ).fetchone()
            d["assigned"] = asgn is not None
            articles_list.append(d)
    finally:
        conn.close()

    return render_template(
        "admin_dashboard.html",
        articles=articles_list,
        total_articles=len(articles_list),
        total_reviewers=total_reviewers,
        pending_count=pending_count,
        confirmed_count=confirmed_count,
        threshold=threshold,
    )


@app.route("/admin/set_threshold", methods=["POST"])
def set_threshold():
    err = require_login("admin")
    if err:
        return err

    try:
        threshold = float(request.form.get("threshold", "0.25"))
    except (TypeError, ValueError):
        flash("Invalid threshold.", "danger")
        return redirect("/admin/dashboard")
    if not 0.0 <= threshold <= 1.0:
        flash("Threshold must be between 0 and 1.", "danger")
        return redirect("/admin/dashboard")

    conn = get_db()
    try:
        conn.execute("INSERT OR REPLACE INTO config (key, value) VALUES (?, ?)",
                     ("threshold", str(threshold)))
        conn.commit()
    finally:
        conn.close()
    flash(f"Threshold updated to {threshold:.2f}.", "info")
    return redirect("/admin/dashboard")


@app.route("/admin/articles", methods=["GET", "POST"])
def admin_articles():
    err = require_login("admin")
    if err:
        return err

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        abstract = request.form.get("abstract", "").strip()
        keywords = request.form.get("keywords", "").strip()
        if not title or not abstract or not keywords:
            flash("Please complete all article fields.", "danger")
            return redirect("/admin/articles")

        conn = get_db()
        try:
            conn.execute("""
                INSERT INTO articles (title, abstract, keywords, submission_date)
                VALUES (?, ?, ?, ?)
            """, (title, abstract, keywords, datetime.utcnow().strftime("%Y-%m-%d")))
            conn.commit()
        finally:
            conn.close()
        flash(f'Article "{title[:60]}" added successfully.', "info")
        return redirect("/admin/articles")

    conn = get_db()
    try:
        articles = conn.execute("SELECT * FROM articles ORDER BY id DESC").fetchall()
        articles_list = []
        for a in articles:
            d = dict(a)
            asgn = conn.execute(
                "SELECT 1 FROM assignments WHERE article_id=? AND status='confirmed' LIMIT 1",
                (a["id"],)
            ).fetchone()
            d["assigned"] = asgn is not None
            articles_list.append(d)
    finally:
        conn.close()

    return render_template("admin_articles.html", articles=articles_list)


@app.route("/admin/match/<int:article_id>")
def match_article(article_id):
    err = require_login("admin")
    if err:
        return err

    conn = get_db()
    try:
        article = conn.execute(
            "SELECT * FROM articles WHERE id = ?", (article_id,)
        ).fetchone()
        threshold_row = conn.execute(
            "SELECT value FROM config WHERE key='threshold'"
        ).fetchone()
        all_reviewers = conn.execute(
            "SELECT id, name FROM users WHERE role='reviewer'"
        ).fetchall()
    finally:
        conn.close()

    if not article:
        flash("Article not found.", "danger")
        return redirect("/admin/dashboard")

    threshold = float(threshold_row["value"]) if threshold_row else 0.25
    results = run_matching(article_id, threshold)

    log_audit("matching", article_id=article_id,
              performed_by=session["name"],
              note=f"{len(results)} reviewers above threshold {threshold}")

    return render_template(
        "recommendations.html",
        article=dict(article),
        results=results,
        threshold=threshold,
        all_reviewers=all_reviewers,
    )


@app.route("/admin/confirm", methods=["POST"])
def confirm_assignment():
    err = require_login("admin")
    if err:
        return err

    # These field names match the existing recommendations.html forms.
    try:
        article_id = int(request.form["article_id"])
        reviewer_id = int(request.form["reviewer_id"])
        action = request.form.get("action", "confirm")
        original_id_raw = request.form.get("original_reviewer_id", "").strip()
        original_reviewer_id = int(original_id_raw) if original_id_raw else None
    except (KeyError, TypeError, ValueError):
        flash("Invalid assignment request.", "danger")
        return redirect("/admin/dashboard")

    if action not in ("confirm", "override"):
        flash("Unknown assignment action.", "danger")
        return redirect("/admin/dashboard")
    if action == "override" and original_reviewer_id is None:
        flash("Please select an original reviewer to override.", "danger")
        return redirect(f"/admin/match/{article_id}")
    if action == "override" and original_reviewer_id == reviewer_id:
        flash("Choose a different reviewer for an override.", "warning")
        return redirect(f"/admin/match/{article_id}")

    conn = get_db()
    try:
        article = conn.execute(
            "SELECT id FROM articles WHERE id=?", (article_id,)
        ).fetchone()
        reviewer = conn.execute(
            "SELECT id FROM users WHERE id=? AND role='reviewer'",
            (reviewer_id,)
        ).fetchone()
        if not article or not reviewer:
            flash("Article or reviewer not found.", "danger")
            return redirect("/admin/dashboard")

        already_confirmed = conn.execute("""
            SELECT id FROM assignments
            WHERE article_id=? AND reviewer_id=? AND status='confirmed'
            LIMIT 1
        """, (article_id, reviewer_id)).fetchone()
        if already_confirmed:
            flash("This reviewer is already confirmed for this article.", "warning")
            return redirect(f"/admin/match/{article_id}")

        # An override targets the reviewer selected in the recommendation card.
        # Only remove that reviewer's CONFIRMED assignment, if one exists.
        # Other confirmed reviewers for the article are preserved.
        if action == "override":
            conn.execute("""
                DELETE FROM assignments
                WHERE article_id=? AND reviewer_id=? AND status='confirmed'
            """, (article_id, original_reviewer_id))

        # Recalculate the score on the server instead of trusting a hidden form field.
        # A manual override may intentionally select a reviewer below the threshold.
        all_scores = run_matching(article_id, threshold=0.0)
        score = next(
            (r["score"] for r in all_scores if r["user_id"] == reviewer_id),
            0.0
        )

        # Reuse an existing pending row for this article/reviewer if present.
        pending = conn.execute("""
            SELECT id FROM assignments
            WHERE article_id=? AND reviewer_id=? AND status='pending'
            ORDER BY id LIMIT 1
        """, (article_id, reviewer_id)).fetchone()
        now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
        if pending:
            conn.execute("""
                UPDATE assignments
                SET similarity_score=?, status='confirmed', assigned_on=?
                WHERE id=?
            """, (score, now, pending["id"]))
            conn.execute("""
                DELETE FROM assignments
                WHERE article_id=? AND reviewer_id=? AND status='pending'
            """, (article_id, reviewer_id))
        else:
            conn.execute("""
                INSERT INTO assignments
                (article_id, reviewer_id, similarity_score, status, assigned_on)
                VALUES (?, ?, ?, 'confirmed', ?)
            """, (article_id, reviewer_id, score, now))

        # Clear only stale pending recommendations for this article.
        conn.execute(
            "DELETE FROM assignments WHERE article_id=? AND status='pending'",
            (article_id,)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    reason = request.form.get("override_reason", "").strip()
    note = reason or None
    if action == "override":
        detail = f"Original reviewer ID: {original_reviewer_id}"
        note = f"{detail}; {reason}" if reason else detail
    log_audit(action, article_id=article_id, reviewer_id=reviewer_id,
              performed_by=session["name"], similarity_score=score, note=note)

    flash("Reviewer assignment confirmed." if action == "confirm"
          else "Assignment overridden and confirmed.", "info")
    return redirect("/admin/dashboard")


@app.route("/admin/audit")
def audit_log():
    err = require_login("admin")
    if err:
        return err

    action_filter = request.args.get("action_filter", "")
    search = request.args.get("search", "")

    conn = get_db()
    try:
        query = """
            SELECT al.id, al.action, al.timestamp, al.similarity_score,
                   al.note, al.performed_by,
                   a.title AS article_title,
                   u.name AS reviewer_name
            FROM audit_logs al
            LEFT JOIN articles a ON al.article_id = a.id
            LEFT JOIN users u ON al.reviewer_id = u.id
            WHERE 1=1
        """
        params = []
        if action_filter:
            query += " AND al.action = ?"
            params.append(action_filter)
        if search:
            query += " AND (a.title LIKE ? OR al.performed_by LIKE ?)"
            params += [f"%{search}%", f"%{search}%"]
        query += " ORDER BY al.id DESC"
        logs = conn.execute(query, params).fetchall()
    finally:
        conn.close()

    return render_template("audit_log.html",
                           logs=logs, action_filter=action_filter, search=search)


@app.route("/admin/report")
def download_report():
    """Export confirmed assignments as CSV, PDF, or Word."""
    err = require_login("admin")
    if err:
        return err

    fmt = request.args.get("format", "csv").lower()
    if fmt not in {"csv", "pdf", "word"}:
        flash("Unsupported report format.", "danger")
        return redirect("/admin/dashboard")

    conn = get_db()
    try:
        rows = conn.execute("""
            SELECT a.title, a.keywords, u.name AS reviewer,
                   asgn.similarity_score, asgn.status, asgn.assigned_on
            FROM assignments asgn
            JOIN articles a ON asgn.article_id = a.id
            JOIN users u ON asgn.reviewer_id = u.id
            WHERE asgn.status = 'confirmed'
            ORDER BY asgn.assigned_on DESC
        """).fetchall()
    finally:
        conn.close()


    headers = [
        "Article Title",
        "Keywords",
        "Assigned Reviewer",
        "Relevance Score (%)",
        "Status",
        "Assigned On"
    ]

    data = [
        [
            row["title"] or "",
            row["keywords"] or "",
            row["reviewer"] or "",
            (
                f'{row["similarity_score"] * 100:.1f}%'
                if row["similarity_score"] is not None
                else ""
            ),
            row["status"] or "",
            row["assigned_on"] or ""
        ]
        for row in rows
    ]


    if fmt == "csv":
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(headers)
        writer.writerows(data)
        return Response(
            output.getvalue(),
            mimetype="text/csv",
            headers={"Content-Disposition": "attachment; filename=sarms_assignments.csv"},
        )

    if fmt == "word":
        document = Document()
        section = document.sections[0]
        section.orientation = 1  # Landscape
        section.page_width, section.page_height = section.page_height, section.page_width
        document.add_heading("SARMS — Confirmed Reviewer Assignments", 0)
        document.add_paragraph(
            f"Generated: {datetime.now():%d %B %Y, %H:%M}  |  "
            f"Total confirmed assignments: {len(data)}"
        )
        if not data:
            document.add_paragraph("No confirmed assignments found.")
        else:
            table = document.add_table(rows=1, cols=len(headers))
            table.style = "Table Grid"
            for i, heading in enumerate(headers):
                table.rows[0].cells[i].text = heading
            for values in data:
                cells = table.add_row().cells
                for i, value in enumerate(values):
                    cells[i].text = str(value)
            for cell in table.rows[0].cells:
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.bold = True
                        run.font.size = Pt(9)
        buffer = io.BytesIO()
        document.save(buffer)
        buffer.seek(0)
        return Response(
            buffer.getvalue(),
            mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={"Content-Disposition": "attachment; filename=sarms_assignments.docx"},
        )

    buffer = io.BytesIO()
    pdf = SimpleDocTemplate(
        buffer, pagesize=landscape(A4),
        leftMargin=25, rightMargin=25, topMargin=35, bottomMargin=30,
    )
    styles = getSampleStyleSheet()
    small = ParagraphStyle("SARMSCell", parent=styles["BodyText"],
                           fontName="Helvetica", fontSize=7, leading=9)
    heading = ParagraphStyle("SARMSHeader", parent=small,
                             fontName="Helvetica-Bold", textColor=colors.white)
    story = [
        Paragraph("SARMS — Confirmed Reviewer Assignments", styles["Title"]),
        Paragraph(
            f"Generated: {datetime.now():%d %B %Y, %H:%M} | "
            f"Total confirmed assignments: {len(data)}",
            styles["Normal"]
        ),
        Spacer(1, 16),
    ]
    if not data:
        story.append(Paragraph("No confirmed assignments found.", styles["Normal"]))
    else:
        table_data = [[Paragraph(escape(h), heading) for h in headers]]
        table_data.extend([
            [Paragraph(escape(str(value)), small) for value in record]
            for record in data
        ])
        table = Table(table_data, colWidths=[185, 160, 120, 70, 65, 130],
                      repeatRows=1, hAlign="LEFT")
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0c1a2e")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#f1f5f9")]),
            ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#cbd5e1")),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(table)
    pdf.build(story)
    buffer.seek(0)
    return Response(
        buffer.getvalue(),
        mimetype="application/pdf",
        headers={"Content-Disposition": "attachment; filename=sarms_assignments.pdf"},
    )


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)

#run command python app.py
