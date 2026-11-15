
"""
SARMS — Hybrid TF-IDF Reviewer Matching Engine

Combines:
1. Article keywords and reviewer expertise similarity
2. Article title and reviewer profile similarity
3. Abstract and reviewer profile similarity
4. Character-level similarity
5. Keyword coverage

The final value is a weighted relevance score,
not a probability or pure cosine similarity.
"""

import re
import sqlite3
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import (
    ENGLISH_STOP_WORDS,
    TfidfVectorizer
)
from sklearn.metrics.pairwise import cosine_similarity


DB_PATH = (
    Path(__file__).resolve().parent.parent
    / "database"
    / "sarms.db"
)


def _clean(value):
    """Normalize text before comparison."""
    return " ".join(str(value or "").lower().split())


def _tokens(value):
    """Extract meaningful tokens for keyword coverage."""
    return {
        token
        for token in re.findall(r"[a-z0-9]+", _clean(value))
        if len(token) > 1
        and token not in ENGLISH_STOP_WORDS
    }


def _keyword_coverage(article_keywords,
                      reviewer_keywords,
                      reviewer_areas):
    """
    Calculate the proportion of article keyword
    tokens represented in reviewer expertise.
    """
    article_tokens = _tokens(article_keywords)

    if not article_tokens:
        return 0.0

    reviewer_tokens = _tokens(
        reviewer_keywords + " " + reviewer_areas
    )

    matching_tokens = article_tokens & reviewer_tokens

    return len(matching_tokens) / len(article_tokens)


def _cosine_pairs(queries, documents, analyzer="word"):
    """
    Compute corresponding query/document similarities.

    The vocabulary is fitted across all input texts
    for this factor.
    """

    if not queries:
        return np.zeros(0, dtype=float)

    texts = [
        _clean(text)
        for text in queries + documents
    ]

    if not any(texts):
        return np.zeros(len(queries), dtype=float)

    if analyzer == "char_wb":
        options = {
            "analyzer": "char_wb",
            "ngram_range": (3, 5),
            "sublinear_tf": True,
            "strip_accents": "unicode"
        }
    else:
        options = {
            "stop_words": "english",
            "ngram_range": (1, 2),
            "sublinear_tf": True,
            "strip_accents": "unicode"
        }

    try:
        vectorizer = TfidfVectorizer(**options)

        matrix = vectorizer.fit_transform(texts)

    except ValueError:
        return np.zeros(len(queries), dtype=float)

    count = len(queries)

    # TF-IDF vectors are L2-normalized by default.
    # Their dot product equals cosine similarity.
    scores = (
        matrix[:count]
        .multiply(matrix[count:])
        .sum(axis=1)
    )

    return np.asarray(scores).ravel()


def run_matching(article_id, threshold=0.10):
    """
    Return reviewers ranked by weighted relevance.

    The returned fields match the existing SARMS
    app.py and recommendations.html interface.
    """

    try:
        threshold = float(threshold)
    except (TypeError, ValueError):
        raise ValueError("Threshold must be numeric.")

    if not 0 <= threshold <= 1:
        raise ValueError(
            "Threshold must be between 0 and 1."
        )

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    try:
        article = conn.execute(
            "SELECT * FROM articles WHERE id = ?",
            (article_id,)
        ).fetchone()

        if article is None:
            return []

        reviewers = conn.execute("""
            SELECT
                u.id AS user_id,
                u.name,
                rp.research_areas,
                rp.expertise_keywords,
                rp.biography
            FROM users u
            JOIN reviewer_profiles rp
                ON rp.user_id = u.id
            WHERE u.role = 'reviewer'
                AND TRIM(
                    COALESCE(rp.research_areas, '')
                ) != ''
                AND TRIM(
                    COALESCE(rp.expertise_keywords, '')
                ) != ''
            ORDER BY u.id
        """).fetchall()

    finally:
        conn.close()

    if not reviewers:
        return []

    # Article fields
    title = _clean(article["title"])
    abstract = _clean(article["abstract"])
    keywords = _clean(article["keywords"])

    if not any((title, abstract, keywords)):
        return []

    # Reviewer fields
    research_areas = [
        _clean(r["research_areas"])
        for r in reviewers
    ]

    expertise_keywords = [
        _clean(r["expertise_keywords"])
        for r in reviewers
    ]

    biographies = [
        _clean(r["biography"])
        for r in reviewers
    ]

    combined_profiles = [
        f"{area} {kw} {bio}".strip()
        for area, kw, bio in zip(
            research_areas,
            expertise_keywords,
            biographies
        )
    ]

    count = len(reviewers)

    # Factor 1: Keyword-to-expertise similarity
    keyword_scores = _cosine_pairs(
        [keywords] * count,
        [
            area + " " + kw
            for area, kw in zip(
                research_areas,
                expertise_keywords
            )
        ]
    )

    # Factor 2: Title-to-profile similarity
    title_scores = _cosine_pairs(
        [title] * count,
        combined_profiles
    )

    # Factor 3: Abstract-to-profile similarity
    abstract_scores = _cosine_pairs(
        [abstract] * count,
        combined_profiles
    )

    # Factor 4: Character-level similarity
    # Helps with related word forms and variations.
    character_scores = _cosine_pairs(
        [title + " " + keywords] * count,
        combined_profiles,
        analyzer="char_wb"
    )

    # Factor 5: Keyword token coverage
    coverage_scores = np.array([
        _keyword_coverage(
            keywords,
            kw,
            area
        )
        for kw, area in zip(
            expertise_keywords,
            research_areas
        )
    ], dtype=float)

    # Weighted hybrid relevance calculation
    final_scores = (
        0.35 * keyword_scores
        + 0.20 * title_scores
        + 0.15 * abstract_scores
        + 0.10 * character_scores
        + 0.20 * coverage_scores
    )

    results = []

    for reviewer, score in zip(
        reviewers,
        final_scores
    ):
        score = float(np.clip(score, 0, 1))

        # Exclude zero-relevance profiles even when
        # the configured threshold is 0.00.
        if score <= 0 or score < threshold:
            continue

        results.append({
            "user_id": reviewer["user_id"],
            "name": reviewer["name"],
            "score": round(score, 4),
            "research_areas": reviewer["research_areas"],
            "expertise_keywords": reviewer[
                "expertise_keywords"
            ]
        })

    # Highest relevance first.
    # Alphabetical tie-breaking keeps results stable.
    results.sort(
        key=lambda item: (
            -item["score"],
            item["name"].casefold()
        )
    )

    return results
