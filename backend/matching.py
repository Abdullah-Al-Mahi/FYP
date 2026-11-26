"""SARMS reviewer ranking: pretrained semantic embeddings + biography-free TF-IDF.

Article attributes: title, abstract, keywords.
Reviewer attributes: research_areas, expertise_keywords.

Default mode: semantic hybrid (SBERT + lexical TF-IDF). The same 0..1
relevance score API is returned to Flask; it is NOT Precision@3 or a
probability of reviewer correctness.

For a comparable TF-IDF-only test, set SARMS_MATCHING_MODE=tfidf in the
terminal before running evaluate.py. No ground-truth answers are used here.
"""

from __future__ import annotations

import os
import re
import sqlite3
from functools import lru_cache
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer

DB_PATH = Path(__file__).resolve().parent.parent / "database" / "sarms.db"
MODEL_NAME = os.getenv("SARMS_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")


def _clean(value):
    return " ".join(str(value or "").lower().split())


def _terms(value):
    return {
        term
        for term in re.findall(r"[a-z0-9]+", _clean(value))
        if len(term) > 1 and term not in ENGLISH_STOP_WORDS
    }


def _coverage(article_keywords, expertise):
    terms = _terms(article_keywords)
    if not terms:
        return 0.0
    return len(terms.intersection(_terms(expertise))) / len(terms)


def _tfidf_matrix(queries, documents, analyzer="word"):
    """Cosine similarity between all articles and eligible reviewers."""
    n_articles, n_reviewers = len(queries), len(documents)
    if not n_articles or not n_reviewers:
        return np.zeros((n_articles, n_reviewers), dtype=np.float32)
    config = {
        "analyzer": analyzer,
        "ngram_range": (3, 5) if analyzer == "char_wb" else (1, 2),
        "stop_words": "english" if analyzer == "word" else None,
        "strip_accents": "unicode",
        "sublinear_tf": True,
    }
    try:
        vectorizer = TfidfVectorizer(**config)
        vectors = vectorizer.fit_transform([_clean(s) for s in queries + documents])
    except ValueError:
        return np.zeros((n_articles, n_reviewers), dtype=np.float32)
    return (vectors[:n_articles] @ vectors[n_articles:].T).toarray().astype(np.float32)


@lru_cache(maxsize=1)
def _embedding_model():
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:
        raise RuntimeError(
            "Sentence Transformers is missing. Run: "
            "python -m pip install -r requirements-semantic.txt "
            "(or set SARMS_MATCHING_MODE=tfidf for TF-IDF-only mode)."
        ) from exc
    try:
        return SentenceTransformer(MODEL_NAME, device="cpu")
    except Exception as exc:
        raise RuntimeError(
            f"Could not load embedding model {MODEL_NAME!r}. "
            "The first use needs internet to download the model; "
            "subsequent runs use the local Hugging Face cache. "
            "Alternatively set SARMS_MATCHING_MODE=tfidf."
        ) from exc


def _semantic_matrix(queries, documents, model):
    """Normalized embedding dot products; signed cosine is clipped to [0,1]."""
    if not queries or not documents:
        return np.zeros((len(queries), len(documents)), dtype=np.float32)
    q = model.encode(queries, batch_size=32, show_progress_bar=False,
                     convert_to_numpy=True, normalize_embeddings=True)
    d = model.encode(documents, batch_size=32, show_progress_bar=False,
                     convert_to_numpy=True, normalize_embeddings=True)
    return np.clip(np.asarray(q) @ np.asarray(d).T, 0.0, 1.0).astype(np.float32)


def _database_fingerprint():
    """Invalidate cached rankings if SQLite or its WAL changes."""
    parts = []
    for path in (DB_PATH, Path(str(DB_PATH) + "-wal")):
        try:
            st = path.stat()
            parts.append((st.st_mtime_ns, st.st_size))
        except FileNotFoundError:
            parts.append((0, 0))
    return tuple(parts)


@lru_cache(maxsize=2)
def _rank_all(_fingerprint, mode):
    """Compute rankings once per database version, rather than per request.

    No evaluation labels, article ground truth, or reviewer names are used to
    construct ranking scores. Names only break score ties deterministically.
    """
    if not DB_PATH.is_file():
        raise FileNotFoundError(f"SARMS database missing: {DB_PATH}")
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        articles = [dict(row) for row in conn.execute(
            "SELECT id, title, abstract, keywords FROM articles ORDER BY id"
        )]
        reviewers = [dict(row) for row in conn.execute("""
            SELECT u.id AS user_id, u.name,
                   rp.research_areas, rp.expertise_keywords
              FROM users AS u
              JOIN reviewer_profiles AS rp ON rp.user_id = u.id
             WHERE u.role = 'reviewer'
               AND TRIM(COALESCE(rp.research_areas, '')) <> ''
               AND TRIM(COALESCE(rp.expertise_keywords, '')) <> ''
             ORDER BY u.id
        """)]

    if not articles or not reviewers:
        return {a["id"]: [] for a in articles}

    titles = [_clean(a["title"]) for a in articles]
    abstracts = [_clean(a["abstract"]) for a in articles]
    keywords = [_clean(a["keywords"]) for a in articles]
    profiles = [
        _clean(r["research_areas"]) + ". " + _clean(r["expertise_keywords"])
        for r in reviewers
    ]

    # The lexical comparator retains the biography-free baseline approach.
    lexical = (
        0.45 * _tfidf_matrix(keywords, profiles)
        + 0.20 * _tfidf_matrix(titles, profiles)
        + 0.10 * _tfidf_matrix(abstracts, profiles)
        + 0.10 * _tfidf_matrix(
            [f"{title} {kw}" for title, kw in zip(titles, keywords)],
            profiles, analyzer="char_wb"
        )
        + 0.15 * np.asarray([
            [_coverage(kw, profile) for profile in profiles]
            for kw in keywords
        ], dtype=np.float32)
    )

    if mode == "semantic":
        model = _embedding_model()
        # Title and keywords carry most of the semantic signal. Abstract is
        # supportive, not dominant, to avoid general boilerplate overshadowing
        # technical topic relevance.
        semantic = (
            0.55 * _semantic_matrix(
                [f"Research article: {title}. Topics: {kw}" for title, kw in zip(titles, keywords)],
                profiles, model
            )
            + 0.30 * _semantic_matrix(
                [f"Research topics: {kw}" for kw in keywords],
                profiles, model
            )
            + 0.15 * _semantic_matrix(
                [f"Research abstract: {abstract}" for abstract in abstracts],
                profiles, model
            )
        )
        # Fixed, transparent weighting; never trained on evaluate.py labels.
        scores = 0.60 * semantic + 0.40 * lexical
    else:
        scores = lexical

    scores = np.clip(scores, 0.0, 1.0)
    rankings = {}
    for i, article in enumerate(articles):
        ranked = []
        for reviewer, score in zip(reviewers, scores[i]):
            score = float(score)
            if score <= 0.0:
                continue
            ranked.append({
                "user_id": reviewer["user_id"],
                "name": reviewer["name"],
                "score": round(score, 4),
                "research_areas": reviewer["research_areas"],
                "expertise_keywords": reviewer["expertise_keywords"],
            })
        ranked.sort(key=lambda item: (-item["score"], item["name"].casefold()))
        rankings[article["id"]] = ranked
    return rankings


def run_matching(article_id, threshold=0.10):
    """Existing SARMS API; no Flask or template changes needed."""
    try:
        threshold = float(threshold)
    except (TypeError, ValueError) as exc:
        raise ValueError("Threshold must be numeric") from exc
    if not np.isfinite(threshold) or not 0.0 <= threshold <= 1.0:
        raise ValueError("Threshold must be between 0 and 1")

    mode = os.getenv("SARMS_MATCHING_MODE", "semantic").strip().lower()
    if mode not in ("semantic", "tfidf"):
        raise ValueError("SARMS_MATCHING_MODE must be 'semantic' or 'tfidf'")

    try:
        article_id = int(article_id)
    except (TypeError, ValueError):
        return []
    ranked = _rank_all(_database_fingerprint(), mode).get(article_id, [])
    return [dict(item) for item in ranked if item["score"] >= threshold]
