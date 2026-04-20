# News Reader

A minimal self-hosted news aggregator. n8n workflows pull articles from RSS feeds, score and summarize them via the Claude API, then push them to a FastAPI ingest endpoint. Articles are stored in SQLite and served as a topic-sorted feed.

## How It Works

```
n8n (cron) → RSS fetch → Claude score/summary → POST /ingest → SQLite → Feed UI
```

Each n8n workflow runs daily, handles one topic, and posts enriched articles to the `/ingest` endpoint. The feed UI groups articles by topic, ordered by relevance score.

**Topics:** Tech · AI · Games · Saudi Real Estate

## Stack

| Component | Technology |
|---|---|
| API & feed | FastAPI + Jinja2 |
| Storage | SQLite |
| Automation | n8n (external, self-hosted) |
| AI scoring | Claude Haiku (via n8n HTTP node) |

## API

### `POST /ingest`

Accepts an article payload from n8n.

```json
{
  "title": "string",
  "url": "string",
  "source": "string",
  "topic": "tech | ai | games | saudi_real_estate",
  "score": 7,
  "summary": "string",
  "published_at": "2026-04-20T07:00:00Z"
}
```

Duplicate URLs are silently ignored (`INSERT OR IGNORE`).

### `GET /`

Renders the feed. Returns articles grouped by topic, sorted by score descending.

## Setup

**Requirements:** Python 3.11+

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

**Run:**

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8003
```

The database is created automatically at `data/news.db` on first start. Override the path with the `DB_PATH` environment variable.

**n8n integration:** See [`docs/n8n-workflow.md`](docs/n8n-workflow.md) for the full workflow breakdown — RSS parsing, Claude scoring, and the ingest POST. One workflow per topic; duplicate and swap the RSS URL and topic field per copy.

## Tests

```bash
pytest
```

## Project Structure

```
app/
  main.py        # FastAPI app, routes, Pydantic models
  db.py          # SQLite init, insert, query
  templates/     # Jinja2 feed template
data/            # SQLite database (gitignored)
docs/
  n8n-workflow.md
tests/
requirements.txt
```
