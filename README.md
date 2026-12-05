# Customer Churn Intelligence & Retention System

A subscription-based telecom company is losing customers. This project finds which customer characteristics are linked to churn and predicts which customers are most likely to leave.

The work follows a standard data science life cycle: SQL database, data understanding, cleaning, feature engineering, modelling, evaluation, model explainability, a dashboard and a simple app for the model. See [plan.md](plan.md) for the step-by-step plan and progress.

## Data

`data/raw/telecom_churn_60k.csv`: 60,060 telecom customers, 23 columns, churn rate 30.2%.

## Project structure

| Folder / file | Contents |
|---|---|
| `data/raw/` | Original dataset |
| `sql/` | SQL scripts: create tables, load data, analysis queries |
| `notebooks/` | Analysis and modelling notebook |
| `models/` | Saved final model |
| `dashboard/` | Dash dashboard |
| `gradio_app/` | Gradio app for the model |
| `reports/` | Business report |
| `docker-compose.yml` | PostgreSQL database container (added in step 2) |
| `requirements.txt` | Python packages |

## Setup

Requires Python 3.13 and Docker Desktop.

Create the virtual environment and install the packages (Windows PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Database

The data is stored in PostgreSQL, running in Docker. Docker Desktop must be open.

Start the database. The first start creates the tables and loads the data:

```powershell
docker compose up -d
```

Run the analysis queries:

```powershell
docker exec churn-postgres psql -U churn -d churn -f /sql/analysis_queries.sql
```

Stop the database (the data is kept for the next start):

```powershell
docker compose down
```

See [sql/README.md](sql/README.md) for the tables and the query findings.

Instructions for running the notebook, dashboard and app are added as each step is completed.
