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

## Notebook

The analysis and modelling are in [notebooks/churn_analysis.ipynb](notebooks/churn_analysis.ipynb). It reads its data from the database, so start the database first (see above).

### Running it in VS Code

1. Install the **Python** and **Jupyter** extensions (both by Microsoft) from the Extensions panel.
2. Open the project folder: **File → Open Folder… →** `churn-project`.
3. Make sure Docker Desktop is open and the database is running (`docker compose up -d`).
4. Open `notebooks/churn_analysis.ipynb`.
5. Click **Select Kernel** (top right of the notebook) **→ Python Environments → `.venv`**. VS Code remembers this choice.
6. Click **Restart**, then **Run All**.

### Running it in the browser instead

```powershell
.venv\Scripts\Activate.ps1
jupyter notebook notebooks/churn_analysis.ipynb
```

### Same results every run

Running the notebook again gives exactly the same numbers and plots:
- The SQL query sorts the customers (`ORDER BY customer_id`), so the rows always come in the same order.
- Every random step uses the same seed (`RANDOM_STATE = 42`), so the train / validation / test split and the models are always the same.
- `requirements.txt` fixes the exact version of every package.
- The database is always built from the same CSV file.

## Dashboard

The dashboard reads the `customers_scored` table that the notebook saves in the database, so the database must be running and the notebook must have been run once.

```powershell
.venv\Scripts\Activate.ps1
python dashboard/app.py
```

Then open http://127.0.0.1:8050 in the browser. It shows the churn rate by region, age group, contract type, plan type and tenure year, with filters for region and contract type, and the list of current high-risk customers.

Press `Ctrl+C` in the terminal to stop it. The data is loaded once when the app starts, so restart it after running the notebook again.

## Gradio app

A simple form to predict the churn of one customer with the final model. It loads `models/churn_model.joblib`, which the notebook saves at the end of section 7 (it's already in the repository, and running the notebook again rebuilds it). The app doesn't need the database.

```powershell
.venv\Scripts\Activate.ps1
python gradio_app/app.py
```

Then open http://127.0.0.1:7860 in the browser. The form is pre-filled with a typical customer, and two real example customers (one high risk, one low risk) can be loaded with one click. It shows the churn probability, the prediction (churn if 35% or more) and the risk level. Press `Ctrl+C` in the terminal to stop it.
