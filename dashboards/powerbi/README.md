# Power BI workbooks

This folder is the home for the two AdPulse workbooks. The `.pbix` files are
**not** committed (they are user-built artefacts; see specs for what to build).

## Building the workbooks

1. Open Power BI Desktop.
2. **Get Data → MySQL database**.
   - Server: `localhost:3306`, Database: `adpulse`
   - Choose **DirectQuery** (so dashboards stay in sync with the warehouse).
3. Add the canonical views as data sources:
   - `v_campaign_summary`
   - `v_customer_rfm`
   - `v_email_funnel`
   - plus any of `fact_campaign_performance`, `dim_channel`, `dim_campaign`, `dim_customer`.
4. **View → Themes → Browse → `theme.json`** in this folder.
5. Build pages following the specs:
   - `docs/dashboards/executive_dashboard_spec.md` → `AdPulse_Executive.pbix`
   - `docs/dashboards/deep_dive_dashboard_spec.md` → `AdPulse_CampaignDeepDive.pbix`
6. Save into this folder.

## CSV fallback
If DirectQuery is not available (some Power BI Service configurations), run
`scripts/export_query_results.sh` and import the CSVs from `data/exports/`.
