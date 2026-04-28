# SQL style guide

Inspired by the Mozilla / Mode SQL style guides. Keep queries readable: SQL is
read more often than written.

## Formatting
- **Keywords** in UPPERCASE (`SELECT`, `FROM`, `WHERE`).
- **Identifiers** in lowercase snake_case (`fact_campaign_performance`).
- **One column per line** in `SELECT` clauses with the comma at line end.
- **Indent** continuations 4 spaces; align CTE bodies to 4 spaces.

## Aliases
- Always alias tables when joining (`fact_campaign_performance AS f`).
- Use short, consistent aliases: `f` for facts, `c` for campaigns / customers,
  `ch` for channels, `cb` for customer behavior.

## CTEs over subqueries
Prefer chained CTEs to nested subqueries; they read top-to-bottom and let you
name intermediate result sets.

## Naming
- `dim_*` for dimensions, `fact_*` for facts, `v_*` for views, `ml_*` for
  ML-managed tables.
- Date columns: `*_date` for `DATE`, `*_at` for `TIMESTAMP`.

## Safety
- Always `JOIN` on explicit keys (no implicit `WHERE` joins).
- Always include `ORDER BY` on result sets that humans will read.
- Always include `LIMIT` on chatbot queries — enforced by guardrails.

## Comments
Lead each `.sql` file with a one-line `-- filename.sql` plus a one-sentence
purpose. Inline comments only for non-obvious tricks (window-function intent,
business-rule edge cases).
