# n8n Workflow — News Reader

## Overview

One workflow per topic. Each workflow:
1. Cron trigger (daily)
2. Fetch RSS feed (HTTP Request)
3. Parse RSS articles (Code node)
4. Score + summarize with Claude (HTTP Request)
5. Parse Claude response (Code node)
6. POST to FastAPI /ingest (HTTP Request)

---

## Node 1: Cron Trigger

- Type: Schedule Trigger
- Every day at: 07:00

---

## Node 2: Fetch RSS

- Type: HTTP Request
- Method: GET
- URL: `<your RSS feed URL>`
- Response Format: String (raw XML)

---

## Node 3: Parse RSS (Code Node)

- Type: Code
- Language: JavaScript

```javascript
const xml = $input.first().json.data;
// Simple RSS item extraction — covers most feeds
const items = [];
const itemRegex = /<item>([\s\S]*?)<\/item>/g;
let match;
while ((match = itemRegex.exec(xml)) !== null) {
  const block = match[1];
  const get = (tag) => {
    const m = block.match(new RegExp(`<${tag}[^>]*><!\\[CDATA\\[([\\s\\S]*?)\\]\\]><\\/${tag}>|<${tag}[^>]*>([\\s\\S]*?)<\\/${tag}>`));
    return m ? (m[1] || m[2] || '').trim() : '';
  };
  items.push({
    json: {
      title: get('title'),
      url: get('link'),
      source: 'SOURCE_NAME',   // replace per workflow
      topic: 'tech',            // replace per workflow
      description: get('description').replace(/<[^>]+>/g, '').slice(0, 500),
      published_at: get('pubDate'),
    }
  });
}
return items.slice(0, 20); // cap at 20 articles per run
```

---

## Node 4: Call Claude API (HTTP Request)

- Type: HTTP Request
- Method: POST
- URL: `https://api.anthropic.com/v1/messages`
- Headers:
  - `x-api-key`: `{{ $vars.ANTHROPIC_API_KEY }}`
  - `anthropic-version`: `2023-06-01`
  - `content-type`: `application/json`
- Body (JSON):

```json
{
  "model": "claude-haiku-4-5-20251001",
  "max_tokens": 256,
  "messages": [
    {
      "role": "user",
      "content": "You are a news relevance filter. Score this article's relevance for the topic \"{{ $json.topic }}\" on a scale of 1–10, and write a 2-sentence summary of what it is about.\n\nTopic: {{ $json.topic }}\nTitle: {{ $json.title }}\nDescription: {{ $json.description }}\n\nRespond with JSON only, no extra text:\n{\"score\": <number 1-10>, \"summary\": \"<two sentences>\"}"
    }
  ]
}
```

---

## Node 5: Parse Claude Response (Code Node)

- Type: Code
- Language: JavaScript

```javascript
const items = [];
for (const item of $input.all()) {
  const text = item.json.content[0].text;
  let parsed;
  try {
    parsed = JSON.parse(text);
  } catch {
    // Claude occasionally wraps JSON in markdown — strip it
    const match = text.match(/\{[\s\S]*\}/);
    parsed = match ? JSON.parse(match[0]) : { score: 1, summary: text.slice(0, 200) };
  }
  items.push({
    json: {
      ...item.pairedItem ? $('Parse RSS').item.json : {},
      score: parsed.score,
      summary: parsed.summary,
    }
  });
}
return items;
```

> **Note:** Connect this node to both the Claude API node (for the response) and the Parse RSS node (for the original article fields) so you can merge them.

---

## Node 6: POST to FastAPI (HTTP Request)

- Type: HTTP Request
- Method: POST
- URL: `http://<server-ip>:8003/ingest`
- Body (JSON):

```json
{
  "title": "{{ $json.title }}",
  "url": "{{ $json.url }}",
  "source": "{{ $json.source }}",
  "topic": "{{ $json.topic }}",
  "score": {{ $json.score }},
  "summary": "{{ $json.summary }}",
  "published_at": "{{ $json.published_at }}"
}
```

> **Note:** If `published_at` is null in your RSS item, use n8n's `Set` node before this step to normalise it to an empty string, or remove the field from the body — the FastAPI endpoint accepts `null` for this field.

---

## Setup Steps

1. In n8n, go to **Settings → Environment Variables** and add:
   - `ANTHROPIC_API_KEY` = your key from `D:/claude/mcp-servers/n8n/.env`

2. Create one workflow per topic. Duplicate and change `source`, `topic`, and RSS URL per copy.

3. Topics and their `topic` field values:
   | Label | topic value |
   |---|---|
   | Tech | `tech` |
   | AI | `ai` |
   | Games | `games` |
   | Saudi Real Estate | `saudi_real_estate` |

4. Make sure FastAPI is running and reachable from the n8n server on Tailscale.
   - Dev: `uvicorn app.main:app --host 0.0.0.0 --port 8003`
   - The n8n server (Unraid) and win-pc are both on Tailscale — use the win-pc Tailscale IP: `100.92.166.94`
   - Ingest URL: `http://100.92.166.94:8003/ingest`
