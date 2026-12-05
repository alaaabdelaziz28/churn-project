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

Instructions for running the database, notebook, dashboard and app are added as each step is completed.
