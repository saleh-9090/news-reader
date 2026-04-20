import sqlite3


def _connect(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(path: str) -> None:
    with _connect(path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS articles (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                title        TEXT NOT NULL,
                url          TEXT NOT NULL UNIQUE,
                source       TEXT NOT NULL,
                topic        TEXT NOT NULL,
                score        INTEGER NOT NULL,
                summary      TEXT NOT NULL,
                published_at TEXT,
                fetched_at   TEXT NOT NULL
            )
        """)
        conn.commit()


def insert_article(article: dict, path: str) -> None:
    with _connect(path) as conn:
        conn.execute("""
            INSERT OR IGNORE INTO articles
                (title, url, source, topic, score, summary, published_at, fetched_at)
            VALUES
                (:title, :url, :source, :topic, :score, :summary, :published_at, :fetched_at)
        """, article)
        conn.commit()


def get_articles_by_topic(path: str) -> dict:
    topics = ["tech", "ai", "games", "saudi_real_estate"]
    result = {}
    with _connect(path) as conn:
        for topic in topics:
            rows = conn.execute("""
                SELECT * FROM articles
                WHERE topic = ?
                ORDER BY score DESC, fetched_at DESC
                LIMIT 20
            """, (topic,)).fetchall()
            result[topic] = [dict(r) for r in rows]
    return result
