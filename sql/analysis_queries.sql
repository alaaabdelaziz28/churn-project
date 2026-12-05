-- Churn analysis queries.
-- Each query shows, for each group: the number of customers, how many
-- churned, and the churn rate in percent.
--
-- Run all of them (with the database running):
--   docker exec churn-postgres psql -U churn -d churn -f /sql/analysis_queries.sql


-- 1. Overall churn rate
SELECT
    COUNT(*)                                                    AS customers,
    SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END)              AS churned,
    ROUND(100.0 * AVG(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END), 1) AS churn_rate_pct
FROM customers;


-- 2. Churn by region
SELECT
    region,
    COUNT(*)                                                    AS customers,
    SUM(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END)              AS churned,
    ROUND(100.0 * AVG(CASE WHEN churn = 'Yes' THEN 1 ELSE 0 END), 1) AS churn_rate_pct
FROM customers
GROUP BY region
ORDER BY churn_rate_pct DESC;


-- 3. Churn by contract type
SELECT
    s.contract_type,
    COUNT(*)                                                    AS customers,
    SUM(CASE WHEN c.churn = 'Yes' THEN 1 ELSE 0 END)            AS churned,
    ROUND(100.0 * AVG(CASE WHEN c.churn = 'Yes' THEN 1 ELSE 0 END), 1) AS churn_rate_pct
FROM customers c
JOIN subscriptions s ON s.customer_id = c.customer_id
GROUP BY s.contract_type
ORDER BY churn_rate_pct DESC;


-- 4. Churn by plan type
SELECT
    s.plan_type,
    COUNT(*)                                                    AS customers,
    SUM(CASE WHEN c.churn = 'Yes' THEN 1 ELSE 0 END)            AS churned,
    ROUND(100.0 * AVG(CASE WHEN c.churn = 'Yes' THEN 1 ELSE 0 END), 1) AS churn_rate_pct
FROM customers c
JOIN subscriptions s ON s.customer_id = c.customer_id
GROUP BY s.plan_type
ORDER BY churn_rate_pct DESC;


-- 5. Churn by tenure band (how many years the customer has been with the company)
SELECT
    CASE
        WHEN s.tenure_months < 12 THEN '1. Under 1 year'
        WHEN s.tenure_months < 24 THEN '2. 1-2 years'
        WHEN s.tenure_months < 36 THEN '3. 2-3 years'
        WHEN s.tenure_months < 48 THEN '4. 3-4 years'
        WHEN s.tenure_months < 60 THEN '5. 4-5 years'
        ELSE                           '6. 5+ years'
    END                                                         AS tenure_band,
    COUNT(*)                                                    AS customers,
    SUM(CASE WHEN c.churn = 'Yes' THEN 1 ELSE 0 END)            AS churned,
    ROUND(100.0 * AVG(CASE WHEN c.churn = 'Yes' THEN 1 ELSE 0 END), 1) AS churn_rate_pct
FROM customers c
JOIN subscriptions s ON s.customer_id = c.customer_id
GROUP BY tenure_band
ORDER BY tenure_band;


-- 6. Churn by number of support calls in the last 6 months
SELECT
    sp.support_calls_6m,
    COUNT(*)                                                    AS customers,
    SUM(CASE WHEN c.churn = 'Yes' THEN 1 ELSE 0 END)            AS churned,
    ROUND(100.0 * AVG(CASE WHEN c.churn = 'Yes' THEN 1 ELSE 0 END), 1) AS churn_rate_pct
FROM customers c
JOIN support sp ON sp.customer_id = c.customer_id
GROUP BY sp.support_calls_6m
ORDER BY sp.support_calls_6m;
