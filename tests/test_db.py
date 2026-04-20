import pytest
from app.db import init_db, insert_article, get_articles_by_topic


def test_init_creates_table(tmp_path):
    db_path = str(tmp_path / "test.db")
    init_db(db_path)
    import sqlite3
    conn = sqlite3.connect(db_path)
    rows = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='articles'"
    ).fetchall()
    assert len(rows) == 1


def test_insert_article(tmp_path):
    db_path = str(tmp_path / "test.db")
    init_db(db_path)
    article = {
        "title": "Test Article",
        "url": "https://example.com/1",
        "source": "TechCrunch",
        "topic": "tech",
        "score": 8,
        "summary": "A short summary.",
        "published_at": "2026-04-05T07:00:00+00:00",
        "fetched_at": "2026-04-05T08:00:00+00:00",
    }
    insert_article(article, db_path)
    result = get_articles_by_topic(db_path)
    assert len(result["tech"]) == 1
    assert result["tech"][0]["title"] == "Test Article"


def test_insert_duplicate_url_is_ignored(tmp_path):
    db_path = str(tmp_path / "test.db")
    init_db(db_path)
    article = {
        "title": "Article",
        "url": "https://example.com/1",
        "source": "Source",
        "topic": "ai",
        "score": 7,
        "summary": "Summary.",
        "published_at": None,
        "fetched_at": "2026-04-05T08:00:00+00:00",
    }
    insert_article(article, db_path)
    insert_article(article, db_path)  # second insert — same URL
    result = get_articles_by_topic(db_path)
    assert len(result["ai"]) == 1


def test_get_articles_sorted_by_score_desc(tmp_path):
    db_path = str(tmp_path / "test.db")
    init_db(db_path)
    for score, url in [(5, "https://a.com/1"), (9, "https://a.com/2"), (7, "https://a.com/3")]:
        insert_article({
            "title": f"Article {score}",
            "url": url,
            "source": "S",
            "topic": "tech",
            "score": score,
            "summary": "Summary.",
            "published_at": None,
            "fetched_at": "2026-04-05T08:00:00+00:00",
        }, db_path)
    result = get_articles_by_topic(db_path)
    scores = [a["score"] for a in result["tech"]]
    assert scores == sorted(scores, reverse=True)


def test_get_articles_returns_all_four_topics(tmp_path):
    db_path = str(tmp_path / "test.db")
    init_db(db_path)
    result = get_articles_by_topic(db_path)
    assert set(result.keys()) == {"tech", "ai", "games", "saudi_real_estate"}
