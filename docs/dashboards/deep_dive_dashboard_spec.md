# Campaign Deep Dive Dashboard — Spec

**Audience:** marketing analysts, campaign managers
**Cadence:** continuous, used for in-flight optimization

## Pages

### 1. Campaign performance table
Source: `01_campaign_performance.sql`
- Conditional formatting on `roas` column using ROAS bands (red/amber/green).
- Drill-through to **Trend by week** filtered to selected campaign.

### 2. Trend by week
Source: `02_weekly_trends.sql`
- Two lines per channel: spend (left axis), revenue (right axis).
- WoW delta annotations.

### 3. Audience CPA matrix
Source: `09_cpa_by_audience.sql`
- Heatmap: rows = target_audience, columns = channel, value = CPA.

### 4. Fatigue radar
Source: `08_campaign_fatigue.sql`
- Slope chart of `ctr_first_half` -> `ctr_second_half` per campaign.

### 5. Cohort retention
Source: `05_cohort_retention.sql`
- Standard cohort heatmap with months_since_signup as columns.

## Slicers
Date range, channel, campaign type, audience, location.
