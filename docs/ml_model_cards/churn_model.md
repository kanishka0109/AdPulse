# Churn Model — Card

_Generated: 2026-04-28T17:00:56Z_

## Task
Binary classification of customers as churned (no purchase in last N days) vs active.

## Metrics (held-out test set)

| Metric | Value |
|---|---|
| AUC | 0.5971 |
| Accuracy | 0.6004 |
| Precision | 0.4690 |
| Recall | 0.3081 |
| F1 | 0.3719 |

## Top Features

| feature                |   importance |
|:-----------------------|-------------:|
| response_last_campaign |     0.337393 |
| total_spend            |     0.119237 |
| num_purchases          |     0.116745 |
| income                 |     0.115548 |
| age                    |     0.108307 |
| accepted_campaigns     |     0.102293 |
| web_visits             |     0.100477 |

## Hyperparameters

```yaml
n_estimators: 300
max_depth: 5
learning_rate: 0.08
subsample: 0.9
colsample_bytree: 0.9
eval_metric: auc
```

## Limitations
- Churn label is heuristic (recency threshold) — not an explicit ground-truth churn flag.
- Trained on historical Kaggle data; behavior may not generalize to live operations.
