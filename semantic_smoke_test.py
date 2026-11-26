"""Simple, independent smoke test of SARMS semantic ranking output."""
import os
import sqlite3
from pathlib import Path

from backend.matching import DB_PATH, MODEL_NAME, run_matching


def main():
    os.environ["SARMS_MATCHING_MODE"] = "semantic"
    print("Model:", MODEL_NAME)
    print("Database:", DB_PATH)
    with sqlite3.connect(DB_PATH) as conn:
        record = conn.execute("SELECT id, title FROM articles ORDER BY id LIMIT 1").fetchone()
    if record is None:
        raise SystemExit("No articles in database. Add sample articles first.")
    article_id, title = record
    print("Article:", title)
    print("Loading model and calculating rankings...")
    recommendations = run_matching(article_id, threshold=0.0)
    for index, reviewer in enumerate(recommendations[:3], start=1):
        print(f"{index}. {reviewer['name']} — {reviewer['score']*100:.1f}% relevance")
    if not recommendations:
        print("No eligible reviewers found. Check expertise profiles in the database.")
    else:
        print("Semantic ranking is working. Now run: python evaluate.py")


if __name__ == "__main__":
    main()
