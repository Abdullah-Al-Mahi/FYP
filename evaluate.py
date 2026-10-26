
import sqlite3
import time
from pathlib import Path
from backend.matching import run_matching

DB_PATH = Path(__file__).resolve().parent / "database" / "sarms.db"
REPORT_PATH = Path(__file__).resolve().parent / "evaluation_report.txt"

K = 3
TARGET_PRECISION = 0.70
ARTICLE_PASS_THRESHOLD = 2 / 3

# Thresholds to compare. These are experimental settings.
TEST_THRESHOLDS = [0.00, 0.01, 0.03, 0.05, 0.10, 0.15, 0.20, 0.25]

GROUND_TRUTH = {
    "transformer": ["James Okoye", "Aisha Rahman", "Nadia Bouchard"],
    "medical image": ["Amara Diallo", "Li Wei", "Sofia Petrov"],
    "federated": ["Priya Nair", "Aisha Rahman", "Ivan Kozlov"],
    "intrusion detection": ["Fatima Al-Zahra", "Rajan Patel", "Carlos Mendez"],
    "graph neural": ["Ivan Kozlov", "Carlos Mendez", "James Okoye"],
    "explainable": ["Elena Volkova", "Aisha Rahman", "James Okoye"],
    "reinforcement learning": ["Ahmed Hassan", "Hassan Al-Rashid", "Rajan Patel"],
    "sentiment": ["James Okoye", "Blessing Osei", "Nadia Bouchard"],
    "blockchain": ["Omar Shaikh", "Fatima Al-Zahra", "Kevin Tan"],
    "object detection": ["Li Wei", "Hassan Al-Rashid", "Ahmed Hassan"],
    "quantum": ["Mei Lin", "Aisha Rahman", "Carlos Mendez"],
    "speech": ["Nadia Bouchard", "Aisha Rahman", "James Okoye"],
    "usability": ["Yuki Tanaka", "Samuel Adeyemi", "Elena Volkova"],
    "recommendation": ["Blessing Osei", "Carlos Mendez", "Ivan Kozlov"],
    "edge computing": ["Kevin Tan", "Rajan Patel", "Fatima Al-Zahra"],
    "gene expression": ["Sofia Petrov", "Amara Diallo", "Mei Lin"],
    "smart home": ["Rajan Patel", "Ahmed Hassan", "Kevin Tan"],
    "code review": ["Samuel Adeyemi", "James Okoye", "Elena Volkova"],
    "differential privacy": ["Priya Nair", "Fatima Al-Zahra", "Omar Shaikh"],
    "visual question": ["Li Wei", "James Okoye", "Aisha Rahman"],
    "anomaly detection": ["Rajan Patel", "Carlos Mendez", "Fatima Al-Zahra"],
    "hate speech": ["James Okoye", "Elena Volkova", "Blessing Osei"],
    "machine translation": ["James Okoye", "Nadia Bouchard", "Aisha Rahman"],
    "secure multi-party": ["Priya Nair", "Omar Shaikh", "Fatima Al-Zahra"],
    "lane detection": ["Hassan Al-Rashid", "Li Wei", "Ahmed Hassan"],
    "knowledge graph": ["Ivan Kozlov", "James Okoye", "Carlos Mendez"],
    "brain-computer": ["Sofia Petrov", "Amara Diallo", "Aisha Rahman"],
    "microservices": ["Kevin Tan", "Samuel Adeyemi", "Rajan Patel"],
    "natural language generation": ["James Okoye", "Aisha Rahman", "Blessing Osei"],
    "stock trading": ["Ahmed Hassan", "Carlos Mendez", "Aisha Rahman"],
    "adversarial": ["Fatima Al-Zahra", "Aisha Rahman", "Elena Volkova"],
    "automated machine learning": ["Aisha Rahman", "Carlos Mendez", "Samuel Adeyemi"],
    "emotion recognition": ["Li Wei", "Nadia Bouchard", "Yuki Tanaka"],
    "cybersecurity threat": ["Fatima Al-Zahra", "James Okoye", "Ivan Kozlov"],
    "neural architecture": ["Aisha Rahman", "Mei Lin", "Hassan Al-Rashid"],
    "fake news": ["James Okoye", "Ivan Kozlov", "Elena Volkova"],
    "personalised learning": ["Blessing Osei", "Yuki Tanaka", "James Okoye"],
    "point cloud": ["Hassan Al-Rashid", "Li Wei", "Ahmed Hassan"],
    "hyperparameter": ["Aisha Rahman", "Carlos Mendez", "Samuel Adeyemi"],
    "clinical text": ["Amara Diallo", "James Okoye", "Sofia Petrov"],
    "self-supervised": ["Aisha Rahman", "Li Wei", "Ivan Kozlov"],
    "text-to-sql": ["James Okoye", "Samuel Adeyemi", "Carlos Mendez"],
    "wearable sensor": ["Rajan Patel", "Amara Diallo", "Aisha Rahman"],
    "electronic voting": ["Omar Shaikh", "Fatima Al-Zahra", "Kevin Tan"],
    "neural machine translation": ["James Okoye", "Nadia Bouchard", "Aisha Rahman"],
    "privacy risk": ["Priya Nair", "Fatima Al-Zahra", "Rajan Patel"],
    "continual learning": ["Aisha Rahman", "Carlos Mendez", "Elena Volkova"],
    "secure aggregation": ["Priya Nair", "Omar Shaikh", "Kevin Tan"],
    "aspect-based sentiment": ["James Okoye", "Blessing Osei", "Carlos Mendez"],
    "multi-agent": ["Ahmed Hassan", "Hassan Al-Rashid", "Ivan Kozlov"],
}


def get_relevant_reviewers(article_title):
    title_lower = article_title.lower()

    # Prefer longer, more specific keywords when phrases overlap.
    for keyword in sorted(GROUND_TRUTH, key=len, reverse=True):
        if keyword.lower() in title_lower:
            return GROUND_TRUTH[keyword]

    return []


def normalize_reviewer_name(name):
    name = name.strip().casefold()

    for prefix in ("dr. ", "dr "):
        if name.startswith(prefix):
            name = name[len(prefix):]

    return " ".join(name.split())


def normalize_reviewer_name(name):
    name = name.strip().casefold()

    for prefix in ("dr. ", "dr "):
        if name.startswith(prefix):
            name = name[len(prefix):]

    return " ".join(name.split())


def precision_at_k(recommended, relevant, k=3):
    if not relevant:
        return None

    relevant_names = {
        normalize_reviewer_name(name)
        for name in relevant
    }

    top_k = recommended[:k]

    hits = sum(
        1
        for reviewer in top_k
        if normalize_reviewer_name(reviewer["name"]) in relevant_names
    )

    return hits / k


def evaluate_threshold(articles, threshold):
    results = []
    skipped = []
    total_time_ms = 0.0

    for article in articles:
        relevant = get_relevant_reviewers(article["title"])

        if not relevant:
            skipped.append(article["title"])
            continue

        start = time.perf_counter()
        recommended = run_matching(article["id"], threshold)
        elapsed_ms = (time.perf_counter() - start) * 1000

        total_time_ms += elapsed_ms

        top_three = recommended[:K]

        precision = precision_at_k(
            top_three,
            relevant,
            k=K
        )

        results.append({
            "title": article["title"],
            "relevant": relevant,
            "recommended": [r["name"] for r in top_three],
            "precision": precision,
            "time_ms": elapsed_ms,
            "count": len(top_three),
        })

    scores = [r["precision"] for r in results]

    evaluated = len(results)

    average_precision = (
        sum(scores) / evaluated if evaluated else 0.0
    )

    average_time = (
        total_time_ms / evaluated if evaluated else 0.0
    )

    passed = sum(
        1 for score in scores
        if score >= ARTICLE_PASS_THRESHOLD
    )

    full_top_three = sum(
        1 for r in results
        if r["count"] == K
    )

    at_least_one = sum(
        1 for r in results
        if r["count"] >= 1
    )

    return {
        "threshold": threshold,
        "results": results,
        "skipped": skipped,
        "evaluated": evaluated,
        "average_precision": average_precision,
        "average_time": average_time,
        "total_time": total_time_ms,
        "passed": passed,
        "full_top_three": full_top_three,
        "at_least_one": at_least_one,
    }


def print_detailed_results(evaluation):
    print("\n" + "=" * 75)
    print(
        f"  DETAILED RESULTS — Threshold "
        f"{evaluation['threshold']:.2f}"
    )
    print("=" * 75)

    print(
        f"{'#':<4} "
        f"{'Article':<42} "
        f"{'P@3':<6} "
        f"{'Top3':<5} "
        f"{'Result'}"
    )

    print("-" * 75)

    for i, result in enumerate(evaluation["results"], 1):
        status = (
            "PASS"
            if result["precision"] >= ARTICLE_PASS_THRESHOLD
            else "FAIL"
        )

        print(
            f"{i:<4}"
            f"{result['title'][:40]:<42}"
            f"{result['precision']:<6.2f}"
            f"{result['count']:<5}"
            f"{status}"
        )


def print_comparison(evaluations, database_threshold):
    print("\n" + "=" * 78)
    print("  SARMS — THRESHOLD COMPARISON")
    print("=" * 78)

    print(
        f"{'Threshold':<12}"
        f"{'Avg P@3':<12}"
        f"{'Passed':<12}"
        f"{'Full Top3':<14}"
        f"{'At Least 1':<14}"
        f"{'Avg ms'}"
    )

    print("-" * 78)

    for evaluation in evaluations:
        print(
            f"{evaluation['threshold']:<12.2f}"
            f"{evaluation['average_precision']:<12.4f}"
            f"{evaluation['passed']:<12}"
            f"{evaluation['full_top_three']:<14}"
            f"{evaluation['at_least_one']:<14}"
            f"{evaluation['average_time']:.1f}"
        )

    print("-" * 78)
    print(f"  Database threshold : {database_threshold:.2f}")
    print(f"  Precision target   : {TARGET_PRECISION:.2f}")


def save_report(evaluations, database_threshold, best):
    with REPORT_PATH.open("w", encoding="utf-8") as f:
        f.write("SARMS Precision@3 Evaluation Report\n")
        f.write("=" * 75 + "\n\n")

        f.write(f"Database threshold: {database_threshold:.2f}\n")
        f.write(f"Articles tested: {evaluations[0]['evaluated']}\n")
        f.write(f"Target average P@3: {TARGET_PRECISION:.2f}\n\n")

        f.write("THRESHOLD COMPARISON\n")
        f.write("-" * 75 + "\n")

        f.write(
            f"{'Threshold':<12}"
            f"{'Avg P@3':<12}"
            f"{'Passed':<12}"
            f"{'Full Top3':<14}"
            f"{'At Least 1'}\n"
        )

        for e in evaluations:
            f.write(
                f"{e['threshold']:<12.2f}"
                f"{e['average_precision']:<12.4f}"
                f"{e['passed']:<12}"
                f"{e['full_top_three']:<14}"
                f"{e['at_least_one']}\n"
            )

        f.write("\n")
        f.write(
            f"Best tested threshold by average P@3: "
            f"{best['threshold']:.2f}\n"
        )

        f.write(
            f"Best tested average P@3: "
            f"{best['average_precision']:.4f}\n"
        )

        achieved = (
            "YES"
            if best["average_precision"] >= TARGET_PRECISION
            else "NO"
        )

        f.write(f"Target achieved: {achieved}\n")

        f.write("\nDETAILED RESULTS AT BEST TESTED THRESHOLD\n")
        f.write("-" * 75 + "\n")

        for r in best["results"]:
            f.write(f"\nArticle: {r['title']}\n")
            f.write(f"Expected: {', '.join(r['relevant'])}\n")
            f.write(
                "Recommended: "
                + (
                    ", ".join(r["recommended"])
                    if r["recommended"]
                    else "(none)"
                )
                + "\n"
            )
            f.write(f"Precision@3: {r['precision']:.4f}\n")
            f.write(f"Returned reviewers: {r['count']}\n")

        if best["skipped"]:
            f.write("\nSKIPPED ARTICLES\n")
            for title in best["skipped"]:
                f.write(f"- {title}\n")


def run_evaluation():
    print("evaluate.py loaded — starting...", flush=True)

    print("=" * 75)
    print("  SARMS — Precision@3 Threshold Evaluation")
    print("=" * 75)

    if not DB_PATH.exists():
        print(f"ERROR: Database not found: {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        articles = conn.execute(
            "SELECT * FROM articles ORDER BY id"
        ).fetchall()

        threshold_row = conn.execute(
            "SELECT value FROM config WHERE key='threshold'"
        ).fetchone()

    finally:
        conn.close()

    database_threshold = (
        float(threshold_row["value"])
        if threshold_row
        else 0.10
    )

    print(f"  Database threshold : {database_threshold:.2f}")
    print(f"  Total articles     : {len(articles)}")
    print(f"  Thresholds tested  : {len(TEST_THRESHOLDS)}")
    print("=" * 75)

    evaluations = []

    for threshold in TEST_THRESHOLDS:
        print(
            f"\nTesting threshold {threshold:.2f} ...",
            flush=True
        )

        evaluation = evaluate_threshold(
            articles,
            threshold
        )

        evaluations.append(evaluation)

        print(
            f"  Average P@3 : "
            f"{evaluation['average_precision']:.4f}"
        )

        print(
            f"  Passed      : "
            f"{evaluation['passed']} / "
            f"{evaluation['evaluated']}"
        )

        print(
            f"  Full Top 3  : "
            f"{evaluation['full_top_three']} / "
            f"{evaluation['evaluated']}"
        )

    print_comparison(
        evaluations,
        database_threshold
    )

    # Select the highest measured Precision@3.
    # This does not change the database configuration.
    best = max(
        evaluations,
        key=lambda e: (
            e["average_precision"],
            e["full_top_three"]
        )
    )

    print("\n" + "=" * 75)
    print("  SUMMARY")
    print("=" * 75)

    print(
        f"  Best tested threshold : "
        f"{best['threshold']:.2f}"
    )

    print(
        f"  Average Precision@3   : "
        f"{best['average_precision']:.4f}"
    )

    print(
        f"  Target               : >= {TARGET_PRECISION:.2f}"
    )

    print(
        "  Target achieved      : "
        + (
            "YES"
            if best["average_precision"] >= TARGET_PRECISION
            else "NO"
        )
    )

    print(
        f"  Articles passed      : "
        f"{best['passed']} / {best['evaluated']}"
    )

    print(
        f"  Full Top 3 returned  : "
        f"{best['full_top_three']} / {best['evaluated']}"
    )

    print(
        f"  Avg match time       : "
        f"{best['average_time']:.1f} ms"
    )

    print("=" * 75)

    print_detailed_results(best)

    save_report(
        evaluations,
        database_threshold,
        best
    )

    print(
        f"\n  Saved to {REPORT_PATH.name}",
        flush=True
    )

    print(
        "  Database threshold was NOT changed.",
        flush=True
    )


if __name__ == "__main__":
    run_evaluation()
