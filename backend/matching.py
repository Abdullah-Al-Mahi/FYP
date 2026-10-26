import sqlite3
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DB_PATH = "database/sarms.db"


def get_combined_text_article(article):
    parts = []
    if article["title"]:
        # Title repeated 3 times to give it more weight
        parts.append(article["title"] + " " + article["title"] + " " + article["title"])
    if article["abstract"]:
        parts.append(article["abstract"])
    if article["keywords"]:
        # Keywords repeated twice for extra weight
        parts.append(article["keywords"] + " " + article["keywords"])
    return " ".join(parts)


def get_combined_text_reviewer(profile):
    parts = []
    if profile["research_areas"]:
        # Research areas repeated twice for weight
        parts.append(profile["research_areas"] + " " + profile["research_areas"])
    if profile["expertise_keywords"]:
        # Keywords repeated twice
        parts.append(profile["expertise_keywords"] + " " + profile["expertise_keywords"])
    if profile["biography"]:
        parts.append(profile["biography"])
    return " ".join(parts)


def run_matching(article_id, threshold=0.10):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    # Fetch article
    article = conn.execute(
        "SELECT * FROM articles WHERE id = ?", (article_id,)
    ).fetchone()

    if not article:
        conn.close()
        return []

    # Fetch only reviewers with complete profiles
    reviewers = conn.execute("""
        SELECT u.id as user_id, u.name,
               rp.research_areas, rp.expertise_keywords, rp.biography
        FROM reviewer_profiles rp
        JOIN users u ON rp.user_id = u.id
        WHERE rp.research_areas IS NOT NULL
          AND rp.research_areas != ''
          AND rp.expertise_keywords IS NOT NULL
          AND rp.expertise_keywords != ''
    """).fetchall()
    conn.close()

    if not reviewers:
        return []

    article_text   = get_combined_text_article(article)
    reviewer_texts = [get_combined_text_reviewer(r) for r in reviewers]

    # Check article text is not empty
    if not article_text.strip():
        return []

    # Combine all texts for vectorisation
    all_texts = [article_text] + reviewer_texts

    try:
        vectorizer  = TfidfVectorizer(
            stop_words='english',
            ngram_range=(1, 2),
            min_df=1,
            sublinear_tf=True
        )
        tfidf_matrix = vectorizer.fit_transform(all_texts)
    except ValueError:
        return []

    # Cosine similarity between article (index 0) and each reviewer
    article_vec   = tfidf_matrix[0]
    reviewer_vecs = tfidf_matrix[1:]
    scores        = cosine_similarity(article_vec, reviewer_vecs).flatten()

    # Build results
    results = []
    for i, reviewer in enumerate(reviewers):
        score = round(float(scores[i]), 4)
        if score >= threshold:
            results.append({
                "user_id":        reviewer["user_id"],
                "name":           reviewer["name"],
                "score":          score,
                "research_areas": reviewer["research_areas"],
                "expertise_keywords": reviewer["expertise_keywords"],
            })

    # Sort descending by score
    results.sort(key=lambda x: x["score"], reverse=True)
    return results
