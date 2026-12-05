# SQL database

The project's data lives in a PostgreSQL database that runs in a Docker container, so nothing has to be installed on the laptop except Docker Desktop.

## How it is built

The first time the container starts, PostgreSQL runs the two scripts in `setup/` in order:

| Script | What it does |
|---|---|
| `01_load_raw_data.sql` | Creates `raw_customers`, a table with the same columns as the CSV file, and copies the CSV into it exactly as it is (60,060 rows) |
| `02_create_tables.sql` | Splits the data into four tables and removes the duplicated customers |

## Tables

All four tables have one row per customer and are linked by `customer_id`.

| Table | Columns |
|---|---|
| `customers` | customer_id, gender, age, region, partner, dependents, churn |
| `subscriptions` | customer_id, tenure_months, contract_type, plan_type, internet_service, has_promo, avg_monthly_data_gb, avg_monthly_call_minutes, avg_monthly_sms, usage_change_3m |
| `transactions` | customer_id, payment_method, monthly_charges, total_charges, roaming_charges, late_payments_12m |
| `support` | customer_id, support_calls_6m, dropped_calls_3m |

The CSV has 60 customers that appear twice, as exact copies of the same row. The tables keep one copy of each, so they hold **60,000 customers**.

## Analysis queries

`analysis_queries.sql` holds six queries. Each one shows the number of customers, how many churned and the churn rate for each group.

### What we found

| Query | Result |
|---|---|
| 1. Overall | 18,127 of 60,000 customers churned: **30.2%** |
| 2. Region | Every region is between 29.7% and 30.7%. **Region makes almost no difference** |
| 3. Contract type | Month-to-month **45.9%**, one year 15.9%, two year **5.1%** |
| 4. Plan type | Premium **39.8%**, Standard 30.8%, Basic **24.7%** |
| 5. Tenure | Under 1 year **52.1%**, falling steadily every year to **3.8%** after 5 years |
| 6. Support calls (last 6 months) | 0 calls **21.0%**, rising with every call to **50.0%** at 4 calls. Above 4 calls the rate is higher still, but very few customers make that many calls |

### What we decide

- **Contract type, tenure and support calls show the strongest patterns.** We expect them to be important in the model, and we will look at them first in the EDA (step 4).
- **Churn keeps rising with every extra support call.** This suggests that service problems drive churn, so in step 6 we will test a "total service issues" feature (support calls + dropped calls).
- **Premium customers churn the most, even though Premium is the most expensive plan.** Price may be the reason, so in the EDA we will compare monthly charges between churned and retained customers.
- **Region alone does not separate churners.** We keep it in the data, because the dashboard must show churn by segment, but we do not expect it to help the model much.
