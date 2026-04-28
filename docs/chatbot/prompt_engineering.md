# Prompt engineering

## System prompt structure

`chatbot/prompts/system_prompt.md` is the authoritative prompt. Sections:
1. Persona (senior marketing analyst).
2. Strict rules — read-only, single statement, must LIMIT, must use
   canonical metrics.
3. Output format — narrative, SQL, table.
4. Metric glossary (subset of `docs/metrics_glossary.md`).
5. Schema (injected at runtime from `information_schema.columns`).

## Few-shot strategy

`chatbot/prompts/few_shot_examples.md` ships four hand-picked Q-to-SQL
examples that cover the most common shapes (ranking, grouping, RFM
classification, ratio metric). They follow the same exact formatting rules
as the system prompt.

## Why two LLM calls?

The agent does two passes:
1. Generate ONE SQL block.
2. Given the result rows, write a one-paragraph narrative.

This stops the LLM from inventing numbers in the narrative — the narrative
is constrained to the rows the executor actually returned.

## Known failure modes

- LLM picks a column that exists in the schema description but doesn't fit
  the question's aggregation grain. Mitigation: prefer the canonical views
  (`v_*`).
- LLM forgets `LIMIT`. Mitigation: guardrail injects a default limit.
- LLM hallucinates a missing-but-plausible column. Mitigation: schema
  retriever pulls the real column list at runtime, so the system prompt
  always reflects ground truth.
