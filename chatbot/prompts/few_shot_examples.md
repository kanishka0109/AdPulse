# Few-shot examples

### Q: Top 5 campaigns by ROAS last month
```sql
SELECT campaign_name, channel_name, ROUND(roas, 3) AS roas, ROUND(spend, 2) AS spend
FROM v_campaign_summary
WHERE last_perf_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
  AND spend > 0
ORDER BY roas DESC
LIMIT 5;
```

### Q: Email open rate per campaign, top 10 by volume
```sql
SELECT last_campaign_name, emails_sent,
       ROUND(open_rate, 4) AS open_rate
FROM v_email_funnel
ORDER BY emails_sent DESC
LIMIT 10;
```

### Q: How many customers in each RFM segment?
```sql
SELECT
    CASE
        WHEN r_score = 1 AND f_score <= 2 AND m_score <= 2 THEN 'Champion'
        WHEN r_score <= 2 AND f_score <= 2                   THEN 'Loyal'
        WHEN r_score <= 2 AND f_score >= 3                   THEN 'Recent'
        WHEN r_score >= 4 AND f_score <= 2                   THEN 'At Risk'
        WHEN r_score = 5 AND f_score >= 4                    THEN 'Lost'
        ELSE 'Potential'
    END AS segment,
    COUNT(*) AS customers
FROM v_customer_rfm
GROUP BY segment
ORDER BY customers DESC;
```

### Q: Which channel has the highest CPA?
```sql
SELECT channel_name,
       ROUND(SUM(spend) / NULLIF(SUM(conversions),0), 2) AS cpa
FROM v_campaign_summary
GROUP BY channel_name
ORDER BY cpa DESC
LIMIT 10;
```
