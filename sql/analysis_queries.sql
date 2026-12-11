-- query: global_kpis
WITH totals AS (
    SELECT
        ROUND(SUM(spend), 2) AS total_spend,
        ROUND(SUM(revenue), 2) AS total_revenue,
        SUM(impressions) AS total_impressions,
        SUM(clicks) AS total_clicks,
        SUM(conversions) AS total_conversions
    FROM ad_performance
)
SELECT
    total_spend,
    total_revenue,
    total_impressions,
    total_clicks,
    total_conversions,
    CASE WHEN total_impressions > 0 THEN ROUND(total_clicks * 100.0 / total_impressions, 2) ELSE 0.0 END AS ctr_pct,
    CASE WHEN total_clicks > 0 THEN ROUND(total_spend / total_clicks, 2) ELSE 0.0 END AS cpc,
    CASE WHEN total_conversions > 0 THEN ROUND(total_spend / total_conversions, 2) ELSE 0.0 END AS cpa,
    CASE WHEN total_spend > 0 THEN ROUND(total_revenue / total_spend, 2) ELSE 0.0 END AS roas
FROM totals;

-- query: monthly_performance
WITH monthly AS (
    SELECT
        report_month,
        ROUND(SUM(spend), 2) AS spend,
        ROUND(SUM(revenue), 2) AS revenue,
        SUM(impressions) AS impressions,
        SUM(clicks) AS clicks,
        SUM(conversions) AS conversions
    FROM ad_performance
    GROUP BY report_month
)
SELECT
    report_month,
    spend,
    revenue,
    impressions,
    clicks,
    conversions,
    CASE WHEN impressions > 0 THEN ROUND(clicks * 100.0 / impressions, 2) ELSE 0.0 END AS ctr_pct,
    CASE WHEN conversions > 0 THEN ROUND(spend / conversions, 2) ELSE 0.0 END AS cpa,
    CASE WHEN spend > 0 THEN ROUND(revenue / spend, 2) ELSE 0.0 END AS roas
FROM monthly
ORDER BY report_month ASC;

-- query: by_objective
SELECT
    objective,
    ROUND(SUM(spend), 2) AS spend,
    ROUND(SUM(revenue), 2) AS revenue,
    SUM(clicks) AS clicks,
    SUM(conversions) AS conversions,
    CASE WHEN SUM(impressions) > 0 THEN ROUND(SUM(clicks) * 100.0 / SUM(impressions), 2) ELSE 0.0 END AS ctr_pct,
    CASE WHEN SUM(conversions) > 0 THEN ROUND(SUM(spend) / SUM(conversions), 2) ELSE 0.0 END AS cpa,
    CASE WHEN SUM(spend) > 0 THEN ROUND(SUM(revenue) / SUM(spend), 2) ELSE 0.0 END AS roas
FROM ad_performance
GROUP BY objective
ORDER BY roas DESC;

-- query: by_placement
SELECT
    placement,
    ROUND(SUM(spend), 2) AS spend,
    ROUND(SUM(revenue), 2) AS revenue,
    SUM(clicks) AS clicks,
    SUM(conversions) AS conversions,
    CASE WHEN SUM(impressions) > 0 THEN ROUND(SUM(clicks) * 100.0 / SUM(impressions), 2) ELSE 0.0 END AS ctr_pct,
    CASE WHEN SUM(clicks) > 0 THEN ROUND(SUM(spend) / SUM(clicks), 2) ELSE 0.0 END AS cpc,
    CASE WHEN SUM(conversions) > 0 THEN ROUND(SUM(spend) / SUM(conversions), 2) ELSE 0.0 END AS cpa,
    CASE WHEN SUM(spend) > 0 THEN ROUND(SUM(revenue) / SUM(spend), 2) ELSE 0.0 END AS roas
FROM ad_performance
GROUP BY placement
ORDER BY roas DESC;

-- query: campaign_ranking
SELECT
    campaign_name,
    objective,
    placement,
    ROUND(SUM(spend), 2) AS spend,
    ROUND(SUM(revenue), 2) AS revenue,
    SUM(conversions) AS conversions,
    CASE WHEN SUM(impressions) > 0 THEN ROUND(SUM(clicks) * 100.0 / SUM(impressions), 2) ELSE 0.0 END AS ctr_pct,
    CASE WHEN SUM(conversions) > 0 THEN ROUND(SUM(spend) / SUM(conversions), 2) ELSE 0.0 END AS cpa,
    CASE WHEN SUM(spend) > 0 THEN ROUND(SUM(revenue) / SUM(spend), 2) ELSE 0.0 END AS roas
FROM ad_performance
GROUP BY campaign_name, objective, placement
ORDER BY roas DESC;
