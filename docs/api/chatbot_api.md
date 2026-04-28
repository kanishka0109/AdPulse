# Chatbot HTTP API

`uvicorn chatbot.api.server:app` exposes three endpoints.

## `GET /health`
Health check.
```json
{ "status": "ok" }
```

## `GET /schema`
Returns the warehouse schema description the agent sees.
```json
{ "schema": "TABLE dim_channel ( channel_id int NOT NULL, ... )" }
```

## `POST /ask`
Run a natural-language question.

**Request**
```json
{ "question": "Top 5 campaigns by ROAS in the last 30 days" }
```

**Response**
```json
{
  "answer": "The strongest campaigns last month were ...",
  "sql": "SELECT campaign_name, ... FROM v_campaign_summary ... LIMIT 5",
  "rows": "campaign_name        channel_name      roas    spend ...",
  "error": null
}
```

If the guardrail rejects the SQL, `error` is populated and `rows` is null.
HTTP 500 is returned only on hard failures (DB unreachable, etc.).
