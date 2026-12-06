# Customer Churn Intelligence & Retention System

## Business problem

A subscription-based telecom company is losing customers, but it doesn't know which customers are most likely to leave or which customer characteristics are linked to churn.

This project builds an end-to-end churn analysis and prediction system:
- a **SQL database** (PostgreSQL in Docker) with the customer, subscription, transaction and support data
- an **analysis notebook**: data understanding, cleaning, modelling, model comparison and explainability
- a **churn model** that gives every customer a churn probability and a risk level
- an interactive **dashboard** for the business, and a small **app** to score one customer

The main findings and recommendations for the business are in the [business report](reports/business_report.md).

## Results at a glance

- **30.2%** of the 60,000 customers churned.
- The strongest drivers of churn are a **month-to-month contract**, a **short tenure** (52.1% of first-year customers churn), a **drop in usage**, **more support calls and late payments**, the **Premium plan** and **not having a promo**. Gender, region, partner and dependents make almost no difference.
- I compared a **logistic regression** and a **decision tree**: the logistic regression won on the validation set (F1 0.615 vs 0.608). The final model is the **logistic regression trained with mini-batch gradient descent**, with a cutoff of 0.35. On the test set (customers it never saw) it catches **75% of the churners** (F1 = 0.609), compared with 29% for the benchmark logistic regression (F1 = 0.384).
- **3,188 current customers** are at High risk and are listed in the dashboard for the retention team.

## Project workflow

The project follows the data science life cycle. Each notebook section ends with its findings and the decisions taken from them, and the notebook ends with a short summary of all of them. The agreed decisions are listed in [plan.md](plan.md).

| Step | What was done | Where |
|---|---|---|
| 1. Setup | Folder structure, virtual environment, GitHub | this README |
| 2. SQL database | PostgreSQL in Docker, 4 linked tables, churn analysis queries | [sql/](sql/README.md) |
| 3. Split and benchmark | Train / validation / test split (70/15/15), 2 default models as the benchmark | notebook, sections 2 and 3 |
| 4. Data understanding | EDA on the train set: missing values, outliers, patterns | notebook, section 4 |
| 5. Cleaning | Fixes and fills learned on the train set, one hot encoding, scaling | notebook, section 5 |
| 6. Feature engineering | 3 new features tested; they didn't help, so they were dropped | notebook, section 6 |
| 7. Modelling | Logistic regression (mini-batch gradient descent) and decision tree, overfitting checks, tuning and cutoffs | notebook, section 7 |
| 8. Test evaluation | Final model vs benchmark on the test set | notebook, section 8 |
| 9. Explainability and scoring | SHAP summary and dependence plots, then all customers scored and saved to the database | notebook, sections 9 and 10 |
| 10. Dashboard | Dash dashboard | [dashboard/](dashboard/app.py) |
| 11. App | Gradio app to score one customer | [gradio_app/](gradio_app/app.py) |
| 12. Report | Business report and this README | [reports/](reports/business_report.md) |

## Data

`data/raw/telecom_churn_60k.csv`: 60,060 rows and 23 columns. 60 customers appear twice as exact copies, so the database keeps **60,000 customers**.

The notebook's EDA uses the train set only (42,000 customers), while the SQL analysis, the dashboard and the business report use all 60,000 customers, so some percentages differ a little between them.

### Data dictionary

| Column | Type | Description | Missing values |
|---|---|---|---|
| `customer_id` | text | Unique customer ID (e.g. TC-000001) | |
| `gender` | text | Female / Male | |
| `age` | number | Age in years (18 to 85) | 1,183 |
| `region` | text | Alexandria, Cairo, Canal, Delta, Giza, Upper Egypt | |
| `partner` | text | Has a partner: Yes / No | |
| `dependents` | text | Has dependents: Yes / No | |
| `tenure_months` | number | Months with the company (1 to 72) | |
| `contract_type` | text | Month-to-month, One year, Two year | |
| `plan_type` | text | Basic, Standard, Premium | |
| `payment_method` | text | Bank transfer, Cash, Credit card, Mobile wallet | 913 |
| `internet_service` | text | DSL, Fiber, Mobile data only, No internet | |
| `monthly_charges` | number | Monthly charge (80 to 543; 40 values, 27 of them in the train set, were entered 10 times too high and are fixed in the cleaning) | |
| `total_charges` | number | Total charged so far (close to tenure × monthly charges) | 598 |
| `avg_monthly_data_gb` | number | Average monthly data use in GB (0 to 93.5) | 1,747 |
| `avg_monthly_call_minutes` | number | Average monthly call minutes (4 to 1,730) | |
| `avg_monthly_sms` | number | Average monthly SMS (14 to 61) | |
| `roaming_charges` | number | Roaming charges (0 for most customers, up to 110.9) | |
| `usage_change_3m` | number | Change in usage over the last 3 months (-0.2 = dropped by 20%; from -0.9 to 0.97) | |
| `support_calls_6m` | number | Support calls in the last 6 months (0 to 10) | |
| `dropped_calls_3m` | number | Dropped calls in the last 3 months (0 to 8) | |
| `late_payments_12m` | number | Late payments in the last 12 months (0 to 7) | |
| `has_promo` | text | Has a promotion: Yes / No | |
| `churn` | text | **Target**: the customer left (Yes / No) | |

The missing values are counted on the raw CSV (60,060 rows).

## How to run everything

Requires Python 3.13 and Docker Desktop. All commands run from the project folder in Windows PowerShell.

### 1. Setup

Create the virtual environment and install the packages (once):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

In every new terminal, activate the virtual environment first with `.venv\Scripts\Activate.ps1`. If PowerShell blocks it, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once.

`requirements.txt` fixes the versions of the packages, and the notebook uses a fixed random seed (42) and a sorted SQL query, so it gives the same results on every run.

### 2. Database

Open Docker Desktop, then start the database. The first start creates the tables and loads the data:

```powershell
docker compose up -d
```

Run the SQL analysis queries (see [sql/README.md](sql/README.md) for the tables and the findings):

```powershell
docker exec churn-postgres psql -U churn -d churn -f /sql/analysis_queries.sql
```

Stop the database when you're done (the data is kept for the next start):

```powershell
docker compose down
```

### 3. Notebook

The analysis and modelling are in [notebooks/churn_analysis.ipynb](notebooks/churn_analysis.ipynb). It reads its data from the database, and running it also saves the model file, the `customers_scored` table used by the dashboard, and the charts of the business report.

To run it in VS Code:

1. Install the **Python** and **Jupyter** extensions (both by Microsoft).
2. Open the project folder: **File → Open Folder… →** `churn-project`.
3. Make sure the database is running (`docker compose up -d`).
4. Open `notebooks/churn_analysis.ipynb`, click **Select Kernel** (top right) **→ Python Environments → `.venv`**.
5. Click **Restart**, then **Run All**.

### 4. Dashboard

The dashboard reads the `customers_scored` table, so the database must be running and the notebook must have been run once.

```powershell
python dashboard/app.py
```

Then open http://127.0.0.1:8050. It shows the churn rate by region, age group, contract type, plan type and tenure year, with filters for region and contract type, and the list of current high-risk customers. Press `Ctrl+C` to stop it. The data is loaded when the app starts, so restart it after running the notebook again.

### 5. Gradio app

A simple form to predict the churn of one customer. It loads `models/churn_model.joblib` (saved by the notebook at the end of section 7) and doesn't need the database.

```powershell
python gradio_app/app.py
```

Then open http://127.0.0.1:7860. The form is pre-filled with a typical customer, and two real example customers (one high risk, one low risk) can be loaded with one click. It shows the churn probability, the prediction (churn if 35% or more) and the risk level. Press `Ctrl+C` to stop it.
