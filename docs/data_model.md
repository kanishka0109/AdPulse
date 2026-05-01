# Data model

Star schema. Three dimensions, three facts, three reporting views.

## Grain

| Table | Grain |
|---|---|
| `dim_channel` | one row per canonical channel |
| `dim_campaign` | one row per campaign |
| `dim_customer` | one row per customer |
| `fact_campaign_performance` | one row per (campaign, perf_date) |
| `fact_email_performance` | one row per customer (last campaign engaged) |
| `fact_customer_behavior` | one row per customer |

## Foreign keys

```
dim_channel  ◄─── dim_campaign
dim_campaign ◄─── fact_campaign_performance ───▶ dim_channel
dim_customer ◄─── fact_customer_behavior
```

## Generated columns
- `fact_campaign_performance.ctr` = `clicks / impressions`
- `fact_campaign_performance.roas` = `revenue / spend`
- `fact_email_performance.open_rate` = `opens / delivered`
- `fact_email_performance.click_rate` = `clicks / opens`

## Reporting views
- `v_campaign_summary` — per-campaign aggregates with CTR / ROAS / CPA.
- `v_customer_rfm` — NTILE-based R/F/M scores per customer.
- `v_email_funnel` — per-campaign email funnel rates.

## Reference row counts (with the bundled Kaggle CSVs)

| Table | Rows |
|---|---|
| dim_channel | 10 |
| dim_campaign | ~426k (after de-dup) |
| dim_customer | 2,240 |
| fact_campaign_performance | 500,000 |
| fact_email_performance | 2,603 |
| fact_customer_behavior | 2,240 |
