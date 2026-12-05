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

### Findings

1. The overall churn rate is `30.2%`: `18,127` out of `60,000` customers churned.
2. The region makes almost no difference, all the regions are between `29.7%` and `30.7%`.
3. The contract type has a big effect: the month-to-month customers churn `45.9%`, compared with `15.9%` for the one year and only `5.1%` for the two year contract.
4. The Premium customers churn the most (`39.8%`) and the Basic ones the least (`24.7%`).
5. The new customers churn the most: `52.1%` in the first year, and it goes down every year until it reaches `3.8%` after 5 years.
6. The churn rate goes up with every support call, from `21.0%` with no calls to `50.0%` with 4 calls. It's even higher above 4 calls, but very few customers made that many calls.

### Decisions

* The contract type, the tenure and the support calls show the strongest patterns, so I will look at them first in the EDA.
* As the churn goes up with the support calls, the service problems may be a reason for churn. So I will check if the dropped calls show the same pattern, and if so I will test a "service issues" feature (support calls + dropped calls).
* The Premium customers churn the most, and Premium is the most expensive plan, so maybe the price is the reason. I will compare the monthly charges of the churned and the stayed customers in the EDA.
* The region alone doesn't separate the churned customers, but I will keep it, as the dashboard has to show the churn by customer segment.
