# Data

## Layout
```
data/
├── raw/         # immutable Kaggle CSVs — source of truth
├── processed/   # logs, intermediate parquet, fully regenerable
├── profiling/   # ydata-profiling HTML reports
└── exports/     # CSV outputs from sql/analysis/* and ml forecast
```

## Required raw files

| File | Source | Used for |
|---|---|---|
| `social_media_ads.csv.csv` | Kaggle "Social Media Advertisement Performance" | Meta/Insta/Twitter/YouTube/Pinterest perf |
| `marketing_campaign_dataset.csv` | Kaggle "Marketing Campaign Performance" | Google + email mix campaign perf |
| `marketing_campaign.csv` | Kaggle "Customer Personality Analysis" | customer demographics + RFM (tab-separated) |
| `CRM_Cleaned_Data_v1.csv` | Kaggle CRM email-engagement export | email funnel |

Drop them into `data/raw/` unmodified — the ETL handles cleaning.
