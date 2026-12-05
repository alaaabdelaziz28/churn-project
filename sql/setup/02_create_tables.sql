-- Step 2 of the database setup: split the raw data into four tables,
-- one for each area named in the project brief:
--   customers      who the customer is, and whether they churned
--   subscriptions  what they subscribe to and how they use it
--   transactions   what they pay and how they pay
--   support        the service problems they reported
--
-- All four tables have one row per customer and are linked by customer_id.
-- (In a real company, transactions and support would have one row per
-- payment or per call. This dataset is already summarised per customer.)
--
-- The CSV has 60 customers that appear twice, as exact copies of the same
-- row. SELECT DISTINCT keeps only one copy of each.

CREATE TABLE customers AS
SELECT DISTINCT
    customer_id,
    gender,
    age,
    region,
    partner,
    dependents,
    churn
FROM raw_customers;

CREATE TABLE subscriptions AS
SELECT DISTINCT
    customer_id,
    tenure_months,
    contract_type,
    plan_type,
    internet_service,
    has_promo,
    avg_monthly_data_gb,
    avg_monthly_call_minutes,
    avg_monthly_sms,
    usage_change_3m
FROM raw_customers;

CREATE TABLE transactions AS
SELECT DISTINCT
    customer_id,
    payment_method,
    monthly_charges,
    total_charges,
    roaming_charges,
    late_payments_12m
FROM raw_customers;

CREATE TABLE support AS
SELECT DISTINCT
    customer_id,
    support_calls_6m,
    dropped_calls_3m
FROM raw_customers;

-- customer_id is the key of every table. These lines also check that no
-- customer is left twice: they fail if a customer_id is repeated.
ALTER TABLE customers     ADD PRIMARY KEY (customer_id);
ALTER TABLE subscriptions ADD PRIMARY KEY (customer_id);
ALTER TABLE transactions  ADD PRIMARY KEY (customer_id);
ALTER TABLE support       ADD PRIMARY KEY (customer_id);

-- Link the other three tables to the customers table.
ALTER TABLE subscriptions ADD FOREIGN KEY (customer_id) REFERENCES customers (customer_id);
ALTER TABLE transactions  ADD FOREIGN KEY (customer_id) REFERENCES customers (customer_id);
ALTER TABLE support       ADD FOREIGN KEY (customer_id) REFERENCES customers (customer_id);
