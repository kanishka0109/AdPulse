# Tableau workbooks

Tableau alternative to the Power BI workbooks. Build with Tableau Public or
Tableau Desktop.

1. **Connect → MySQL** (`localhost:3306`, db `adpulse`).
2. Add `v_campaign_summary`, `v_customer_rfm`, `v_email_funnel` as live
   connections.
3. Build the two dashboards using the same specs as Power BI:
   - `docs/dashboards/executive_dashboard_spec.md`
   - `docs/dashboards/deep_dive_dashboard_spec.md`
4. Save the workbooks into this folder as `.twbx`.

Channel colors live in `configs/dashboard.yaml`. Tableau does not import a
JSON theme, so set the colors manually using the values in that file.
