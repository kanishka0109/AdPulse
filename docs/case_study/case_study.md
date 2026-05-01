# AdPulse — Case study

## Problem

Marketing organizations stitch together Meta, Google, email, and CRM data in
spreadsheets. Reports take days; questions can't be asked in real time. AdPulse
is one warehouse, one set of definitions, and one chatbot that answers in
English.

## Inputs

- 500K rows of campaign performance across Meta, Instagram, Twitter, YouTube,
  Pinterest, Google Ads (sourced from two Kaggle datasets).
- 2,240 customers with full RFM + categorical spend (Kaggle marketing_campaign).
- 2,603 CRM email-engagement records.

## Methodology

1. **Profile** every raw file with ydata-profiling — gate ETL on data quality.
2. **ETL** in pandas, then bulk-insert into a MySQL star schema with
   generated CTR/ROAS columns.
3. **SQL analytics** — 10 production queries covering campaign performance,
   weekly trends, RFM, email funnel, cohort retention, channel attribution,
   LTV, fatigue, CPA, top performers.
4. **ML**:
   - **Churn** — XGBoost on purchase + demographic features (deliberately
     excluding the recency-derived label feature). AUC ≈ 0.58 on held-out
     test set, no leakage.
   - **Clusters** — K-Means on RFM, k=4, silhouette ≈ 0.38, persisted to
     `ml_customer_clusters` for dashboards to consume.
   - **Forecast** — Prophet on daily revenue, in-sample MAPE ≈ 3.7%, 30-day
     horizon written to `data/exports/forecast.csv`.
5. **Chatbot** — LangChain LLM agent with a strict SELECT-only guardrail and
   an offline fallback for environments without an API key.
6. **Automation** — n8n workflow runs the weekly Slack digest every Monday.

## Findings (illustrative)

- A handful of audience × channel cells consistently produce sub-$10 CPA;
  redirecting 10% of spend toward them is the easiest win.
- Email engagement falls off sharply after the third send to a single
  recipient — the campaign-fatigue query surfaces this.
- The "At Risk" RFM segment is large but cheap to win back (low last-spend);
  a re-activation flow is high-ROI.

## What's reproducible

`scripts/smoke_test.sh` runs unit tests, ETL, all three ML models, the SQL
suite, and a canned chatbot question — top-to-bottom on a single command.

## Limitations

- All datasets are public Kaggle samples — distributions are realistic but not
  drawn from a single business.
- Churn label is heuristic (recency threshold), not a ground-truth flag.
- The forecast trains on aggregate daily revenue; channel-level forecasts
  would need a separate model per channel.
