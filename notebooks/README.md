# Notebooks

Narrative deliverables, **not** production entry points. The production
equivalents live in `pipeline/`, `ml/training/`, and `sql/analysis/`.

| Order | Notebook | Depends on |
|---|---|---|
| 0 | `00_environment_check.ipynb` | venv + .env |
| 1 | `01_eda_social_ads.ipynb` | raw CSV in `data/raw/` |
| 2 | `02_eda_email.ipynb` | raw CRM CSV |
| 3 | `03_eda_customers.ipynb` | raw customer CSV |
| 4 | `04_rfm_exploration.ipynb` | ETL completed (reads from MySQL) |
| 5 | `05_churn_model.ipynb` | ETL completed |
| 6 | `06_customer_clustering.ipynb` | ETL completed |
| 7 | `07_roi_forecasting.ipynb` | ETL completed |

Open with `jupyter lab` from the repo root.
