import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from app.db import init_db, insert_article, get_articles_by_topic


def _db_path() -> str:
    return os.getenv("DB_PATH", "data/news.db")


def _time_ago(dt_str: Optional[str]) -> str:
    if not dt_str:
        return ""
    try:
        dt = datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
        diff = datetime.now(timezone.utc) - dt
        hours = int(diff.total_seconds() / 3600)
        if hours < 1:
            return "just now"
        if hours < 24:
            return f"{hours}h ago"
        return f"{int(hours / 24)}d ago"
    except ValueError:
        return ""


@asynccontextmanager
async def lifespan(app: FastAPI):
    db_path = _db_path()
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    init_db(db_path)
    yield


app = FastAPI(lifespan=lifespan)
templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))

templates.env.filters["time_ago"] = _time_ago


class ArticleIn(BaseModel):
    title: str
    url: str
    source: str
    topic: str
    score: int
    summary: str
    published_at: Optional[str] = None


@app.post("/ingest")
def ingest(article: ArticleIn) -> dict:
    data = article.model_dump()
    data["fetched_at"] = datetime.now(timezone.utc).isoformat()
    insert_article(data, _db_path())
    return {"status": "ok"}


@app.get("/")
def feed(request: Request):
    articles = get_articles_by_topic(_db_path())
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "articles": articles,
            "topics": [
                {"key": "tech", "label": "Tech"},
                {"key": "ai", "label": "AI"},
                {"key": "games", "label": "Games"},
                {"key": "saudi_real_estate", "label": "Saudi Real Estate"},
            ],
        },
    )
