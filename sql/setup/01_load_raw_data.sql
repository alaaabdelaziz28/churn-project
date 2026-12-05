-- Step 1 of the database setup: load the CSV file, exactly as it is,
-- into a table with the same columns. Empty cells become NULL (missing).

CREATE TABLE raw_customers (
    customer_id              TEXT,
    gender                   TEXT,
    age                      NUMERIC,
    region                   TEXT,
    partner                  TEXT,
    dependents               TEXT,
    tenure_months            INTEGER,
    contract_type            TEXT,
    plan_type                TEXT,
    payment_method           TEXT,
    internet_service         TEXT,
    monthly_charges          NUMERIC,
    total_charges            NUMERIC,
    avg_monthly_data_gb      NUMERIC,
    avg_monthly_call_minutes INTEGER,
    avg_monthly_sms          INTEGER,
    roaming_charges          NUMERIC,
    usage_change_3m          NUMERIC,
    support_calls_6m         INTEGER,
    dropped_calls_3m         INTEGER,
    late_payments_12m        INTEGER,
    has_promo                TEXT,
    churn                    TEXT
);

COPY raw_customers
FROM '/data/raw/telecom_churn_60k.csv'
WITH (FORMAT csv, HEADER true);
