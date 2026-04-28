# Analytical SQL

`sql/analysis/` ships ten production queries — one file per business
question. Each is read-only, idempotent, and runnable in MySQL Workbench /
DBeaver.

| File | Question |
|---|---|
| 01 | Top campaigns by ROAS |
| 02 | Weekly trends with WoW deltas |
| 03 | RFM segmentation |
| 04 | Email funnel |
| 05 | Cohort retention |
| 06 | Channel attribution |
| 07 | LTV by RFM segment |
| 08 | Campaign fatigue (CTR halves) |
| 09 | CPA by audience × channel |
| 10 | Top performers by efficiency score |

Style enforced by `docs/sql_style_guide.md`. Auto-export all 10 to CSV with
`bash scripts/export_query_results.sh`.
