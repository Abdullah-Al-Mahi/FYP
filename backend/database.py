"""
database.py — Run once to initialise (or upgrade) the SARMS SQLite database.
Usage:  python database.py
"""
import sqlite3

DB_PATH = "database/sarms.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # ── Users ────────────────────────────────────────────────────────────────
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            name          TEXT    NOT NULL,
            email         TEXT    NOT NULL UNIQUE,
            password      TEXT    NOT NULL,
            role          TEXT    NOT NULL DEFAULT 'reviewer'
        )
    """)

    # ── Reviewer Profiles ────────────────────────────────────────────────────
    c.execute("""
        CREATE TABLE IF NOT EXISTS reviewer_profiles (
            id                 INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id            INTEGER NOT NULL UNIQUE,
            research_areas     TEXT,
            expertise_keywords TEXT,
            biography          TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # ── Articles ─────────────────────────────────────────────────────────────
    c.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            title           TEXT    NOT NULL,
            abstract        TEXT    NOT NULL,
            keywords        TEXT    NOT NULL,
            submission_date TEXT
        )
    """)

    # ── Assignments ───────────────────────────────────────────────────────────
    c.execute("""
        CREATE TABLE IF NOT EXISTS assignments (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            article_id       INTEGER NOT NULL,
            reviewer_id      INTEGER NOT NULL,
            similarity_score REAL,
            status           TEXT    NOT NULL DEFAULT 'pending',
            assigned_on      TEXT,
            FOREIGN KEY (article_id)  REFERENCES articles(id),
            FOREIGN KEY (reviewer_id) REFERENCES users(id)
        )
    """)

    # ── Audit Logs ────────────────────────────────────────────────────────────
    c.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            action           TEXT NOT NULL,
            article_id       INTEGER,
            reviewer_id      INTEGER,
            performed_by     TEXT,
            similarity_score REAL,
            note             TEXT,
            timestamp        TEXT NOT NULL,
            FOREIGN KEY (article_id)  REFERENCES articles(id),
            FOREIGN KEY (reviewer_id) REFERENCES users(id)
        )
    """)

    # ── Config ────────────────────────────────────────────────────────────────
    c.execute("""
        CREATE TABLE IF NOT EXISTS config (
            key   TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    """)
    # Default threshold
    c.execute("""
        INSERT OR IGNORE INTO config (key, value) VALUES ('threshold', '0.25')
        
        CREATE TABLE IF NOT EXISTS user_personal_profiles (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL UNIQUE,
            institution TEXT,
            department  TEXT,
            position    TEXT,
            phone       TEXT,
            website     TEXT,
            orcid       TEXT,
            photo       TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
    """)

    conn.commit()
    conn.close()
    print("✓ Database initialised at", DB_PATH)


if __name__ == "__main__":
    init_db()
