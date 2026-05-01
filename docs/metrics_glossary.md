# Metrics glossary

The single source of truth for every metric in AdPulse.

| Metric | Formula | Where computed |
|---|---|---|
| **CTR** (click-through rate) | `clicks / impressions` | `fact_campaign_performance.ctr` (generated column) |
| **ROAS** (return on ad spend) | `revenue / spend` | `fact_campaign_performance.roas` (generated column) |
| **CPA** (cost per acquisition) | `spend / conversions` | view / query level |
| **CPC** (cost per click) | `spend / clicks` | query level |
| **Conversion rate** | `conversions / clicks` | source `Conversion_Rate` column / query level |
| **Open rate** | `emails_opened / emails_delivered` | `fact_email_performance.open_rate` |
| **CTOR** (click-to-open) | `emails_clicked / emails_opened` | `fact_email_performance.click_rate` |
| **Recency** | days since last purchase | `fact_customer_behavior.recency_days` |
| **Frequency** | total purchases | `num_purchases` |
| **Monetary / LTV (proxy)** | total spend across categories | `total_spend` |

ROAS bands (driving conditional formatting):

| Band | ROAS |
|---|---|
| Red | < 1.5 |
| Amber | 1.5 ≤ ROAS < 3.0 |
| Green | ≥ 3.0 |
