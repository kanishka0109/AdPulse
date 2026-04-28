# Marketing → SQL glossary

| Marketing term | SQL definition |
|---|---|
| spend, ad spend, cost | `SUM(spend)` from `fact_campaign_performance` |
| revenue, sales | `SUM(revenue)` from `fact_campaign_performance` |
| ROAS | `SUM(revenue) / SUM(spend)` |
| CTR, click-through rate | `SUM(clicks) / SUM(impressions)` |
| CPA, cost per acquisition | `SUM(spend) / SUM(conversions)` |
| conversion rate | `SUM(conversions) / SUM(clicks)` |
| open rate | `emails_opened / emails_delivered` |
| CTOR, click-to-open | `emails_clicked / emails_opened` |
| recency | `recency_days` in `fact_customer_behavior` |
| frequency | `num_purchases` |
| monetary, LTV (proxy) | `total_spend` |
| acquisition channel | `dim_customer.acquisition_channel` |
| campaign type | `dim_campaign.campaign_type` |
| audience | `dim_campaign.target_audience` |
