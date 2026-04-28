# Chatbot agent design

## Why a SQL agent (and not vector RAG)?

The questions a marketing team asks ("ROAS by channel last week", "which
audience has the highest CPA on Instagram") are aggregations over structured
facts — exactly what SQL is good at. Vector RAG would either re-derive
aggregations from chunks (lossy) or call SQL anyway. So we go directly to SQL.

## Components

| Layer | Code | Role |
|---|---|---|
| LLM | `chatbot/agent.py:LLMAgent._make_llm` | OpenAI / Anthropic via LangChain chat model |
| System prompt | `chatbot/prompts/system_prompt.md` | metric definitions + schema + format rules |
| Schema retriever | `chatbot/retrievers/schema_retriever.py` | injects allowed-table DDL into the prompt |
| SQL guardrail | `chatbot/tools/sql_tool.py:SafeSQLExecutor` | validates the generated SQL before running |
| Metric tool | `chatbot/tools/metric_tool.py` | deterministic CTR/ROAS/CPA helpers |
| Offline fallback | `chatbot/agent.py:OfflineAgent` | pattern-matches a small set of questions to canned safe SQL |
| API | `chatbot/api/server.py` | FastAPI for `/ask`, `/health`, `/schema` |

## Guardrails (defense in depth)

1. System prompt forbids DDL/DML.
2. The `SafeSQLExecutor`:
   - Strips comments, rejects multiple statements,
   - Requires `SELECT` or `WITH`,
   - Blocks the keyword list from `configs/chatbot.yaml`,
   - Forces a `LIMIT` if missing.
3. `allowed_tables` in `configs/chatbot.yaml` constrain what the LLM is told
   exists.

## Failure modes

- **No API key**: constructs `OfflineAgent` instead of `LLMAgent` — the
  chatbot still answers a handful of canonical questions and prints a hint to
  set `OPENAI_API_KEY`.
- **LLM emits no SQL block**: returns the raw LLM text as `answer` with the
  error "No SQL found".
- **SQL fails guardrail**: returns the offending SQL plus the guardrail
  reason.
