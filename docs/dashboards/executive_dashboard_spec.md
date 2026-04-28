# Executive Overview Dashboard — Spec

**Audience:** CMO, VP Marketing
**Cadence:** weekly review, hourly auto-refresh from MySQL
**Data source:** `v_campaign_summary`, `fact_campaign_performance`, `fact_email_performance`

## KPI band (top of page)

| KPI | SQL | Format |
|---|---|---|
| Total spend (last 30d) | `SUM(spend) WHERE perf_date >= NOW()-30d` | $ #,###.## |
| Total revenue (last 30d) | `SUM(revenue)` | $ #,###.## |
| Blended ROAS | `SUM(revenue)/SUM(spend)` | 0.000 |
| Active campaigns | `COUNT(DISTINCT campaign_id)` | int |
| Email open rate | `v_email_funnel.open_rate` | 0.0% |

ROAS uses the bands in `configs/dashboard.yaml` (red < 1.5, amber < 3.0, green ≥ 3.0).

## Visuals

1. **Spend vs Revenue, daily line** — `fact_campaign_performance` rolled to perf_date.
2. **Channel ROAS bars** — driven by `06_channel_attribution.sql`.
3. **Top 10 campaigns by ROAS table** — driven by `01_campaign_performance.sql`.
4. **Email funnel** — driven by `04_email_funnel.sql`.

## Slicers
- Channel
- Campaign type
- Date range (last 7 / 30 / 90 / YTD)

## Refresh
- DirectQuery against MySQL.
- Optional CSV fallback: `scripts/export_query_results.sh` writes one CSV per
  analysis SQL file to `data/exports/`; the workbook can swap to file mode.
