def test_ingest_stores_article(client):
    resp = client.post("/ingest", json={
        "title": "AI Breakthrough",
        "url": "https://example.com/ai-1",
        "source": "Wired",
        "topic": "ai",
        "score": 9,
        "summary": "A major AI research paper was published.",
        "published_at": "2026-04-05T06:00:00+00:00",
    })
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_ingest_duplicate_returns_ok(client):
    payload = {
        "title": "Same Article",
        "url": "https://example.com/same",
        "source": "Source",
        "topic": "tech",
        "score": 7,
        "summary": "Summary.",
        "published_at": None,
    }
    client.post("/ingest", json=payload)
    resp = client.post("/ingest", json=payload)
    assert resp.status_code == 200


def test_feed_returns_200(client):
    resp = client.get("/")
    assert resp.status_code == 200


def test_feed_contains_all_topic_labels(client):
    resp = client.get("/")
    assert "Tech" in resp.text
    assert "AI" in resp.text
    assert "Games" in resp.text
    assert "Saudi Real Estate" in resp.text


def test_feed_shows_ingested_article(client):
    client.post("/ingest", json={
        "title": "GTA VI confirmed for May",
        "url": "https://example.com/gta6",
        "source": "IGN",
        "topic": "games",
        "score": 9,
        "summary": "Rockstar confirms May 2026 launch.",
        "published_at": None,
    })
    resp = client.get("/")
    assert "GTA VI confirmed for May" in resp.text
