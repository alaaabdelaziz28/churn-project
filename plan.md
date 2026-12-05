# Customer Churn Project — Agreed Plan

Source brief: project 1, "Customer Churn Intelligence & Retention System".
Data: `telecom_churn_60k.csv` (60,060 rows, 23 columns, churn rate 30.2%).
Repo: https://github.com/alaaabdelaziz28/churn-project

## How we work

- **You confirm every decision.** Before acting on any new decision (a method, a threshold, a change suggested by a review), I tell you about it and wait for your OK.
- We do **one step at a time**. After each step I stop, you review, and I only start the next step after your go-ahead.
- **Independent review after each step.** Before handing a step to you, I run a separate review round by a reviewer that did not write the code. It checks that:
  - the step was done correctly: the code runs, there is no data leakage, and every number in the text matches the output;
  - nothing is overengineered: the simplest approach that does the job, basic charts, and code a beginner can explain;
  - the writing follows the agreed style and the findings → decisions flow.
  I fix what the review finds, then tell you what it found and what I changed.
- After you approve a step, I commit it and push it to GitHub.
- **Simplicity over complexity.** This is core, basic work that should be easy to understand and explain to an instructor. No advanced techniques unless you ask for them.
- **Analyse first, then act.** Every decision in the notebook comes from something we found in the step before it. Each notebook section ends with two short notes, written from the real results:
  - **What we found:** the result, with its numbers. Example: *"The decision tree scores F1 = 0.99 on the train set but only 0.62 on the validation set. This large gap is a clear sign of overfitting."*
  - **What we decide:** the action and the reason, which the next section then carries out. Example: *"We will limit the depth of the tree, so it learns general patterns instead of memorising the training rows."*
- Findings are never written in advance. They are written only after the code has run, using the numbers it printed.
- The notebook ends with a short table that lists every finding and the decision it led to, ready for the presentation.

## Agreed decisions

| Topic | Decision |
|---|---|
| Models | Logistic Regression and Decision Tree only |
| Metrics | Precision, recall, F1 score, accuracy and confusion matrix only |
| Validation | Simple train / validation / test split. **No cross-validation** |
| Logistic Regression training | **Mini-batch gradient descent** as the optimizer, batch size **256**, using scikit-learn's `MLPClassifier` with no hidden layer, which is exactly logistic regression (see below). Checked against scikit-learn's standard `LogisticRegression()` |
| Overfitting check | Every model is scored on **both** the train and the validation set. A large gap between them means overfitting |
| Reducing overfitting | Only if we find overfitting. Logistic Regression: **L2 regularization**, and stopping training at the right epoch. Decision Tree: **limiting its depth** (`max_depth`) |
| Tuning | One setting per model, a few values each, scored on the validation set: L2 strength for Logistic Regression, `max_depth` for the Decision Tree |
| Cutoff | Each model tries cutoffs from 0.10 to 0.90 (step 0.05) on the validation set, and keeps the one with the highest F1. The tree's depths are each compared at their own best cutoff. The chosen cutoff is then used for the test set, the dashboard and the Gradio app |
| Choosing the best model | Highest F1 score for the churn class on the validation set, each model at its best cutoff (precision, recall and accuracy shown next to it) |
| SHAP | Same style as the reference notebooks: a summary plot and dependence plots on a sample of rows. Nothing more |
| SQL | PostgreSQL running in a Docker container (`docker-compose`) |
| Notebook | One notebook, one section per step. All cleaning, feature and training code is written in the notebook, where you can see it |
| Dashboard | Dash + Plotly, one page, one code file. It reads **one table from PostgreSQL** (cleaned data + predictions), which the notebook saves there |
| Model interface | Gradio app |
| Data preparation | Missing data usage filled with the median of the customer's internet service. Numerical columns scaled with `StandardScaler` (mean 0, std 1). One-hot encoding keeps one 0/1 column for every category. Both models use the same prepared data |
| Charts | Basic, core charts only, as expected from an entry-level data scientist: bar charts, histograms, box plots, line charts, tables and confusion matrices |
| Writing style | Notebook text is written in your own voice, in the same style as your reference notebooks |
| Reproducibility | The notebook gives the same results on every run: sorted SQL query, fixed random seed (`42`) for every random step, pinned package versions |
| GitHub | One commit per main step, made after you approve it. Commit the CSV. Leave out the course PDF and the two old reference notebooks |

### Gradient descent details

- **The model:** `MLPClassifier(hidden_layer_sizes=(), solver="sgd", batch_size=256, learning_rate_init=0.1, momentum=0, alpha=0, random_state=42)`. A neural network with no hidden layer is exactly logistic regression. scikit-learn's `LogisticRegression` has no mini-batch gradient descent, and `SGDClassifier` updates the weights after every single row, so this is the scikit-learn option with a real batch size.
- `momentum=0` keeps it plain gradient descent. `alpha` is the L2 strength (0 = no regularization).
- Training runs one epoch at a time (`partial_fit`), recording the train and validation loss after each epoch.

- **Why a batch size of 256:** the train set has about 42,000 rows, so one pass over the data (one epoch) makes about 165 weight updates. That is enough updates to learn quickly, and each batch is large enough that the updates are not too noisy. 256 is also a common default.
- **Learning rate:** start with 0.1. If the loss curve jumps up and down instead of going down smoothly, that is a finding, and we lower it.
- **Number of epochs:** start with 50. We record the loss on the train and validation sets after every epoch and plot both curves. If the validation loss stops improving while the train loss keeps falling, the model has started to overfit, and we stop training at that epoch.
- **Starting weights:** `MLPClassifier` starts from small random weights, fixed by the seed 42, and the batches are shuffled with the same seed. For logistic regression the starting point doesn't change the final result, because its loss has one best solution.
- **L2 regularization:** adds a penalty for large weights to the loss. It is added only if the curves or the train/validation scores show overfitting. Strengths to try: `0.001`, `0.01`, `0.1`, `1`.
- **Decision Tree depth:** `max_depth` from 1 to 15, with train and validation F1 plotted for each depth.
- The loss curve is a training tool only. Models are still compared with the five agreed metrics.
- The Decision Tree is not trained with gradient descent: a tree is built by splitting the data, not by updating weights. Its overfitting is controlled by limiting its depth.

## Folder structure

```
churn-project/
├── data/raw/telecom_churn_60k.csv
├── sql/                  SQL scripts: create tables, load data, analysis queries
├── notebooks/            churn_analysis.ipynb
├── models/               saved final model
├── dashboard/app.py      Dash app
├── gradio_app/app.py     Gradio app
├── reports/              business report
├── reference/            course PDF and old notebooks (not pushed to GitHub)
├── docker-compose.yml    PostgreSQL container
├── requirements.txt
├── README.md
└── plan.md
```

## Steps

Status: `[ ]` not started · `[~]` in review · `[x]` approved

### [x] Step 1 — Project setup and GitHub
- Create the folder structure and move the existing files into it.
- Create a Python virtual environment and `requirements.txt`.
- Add `.gitignore` (virtual environment, `reference/`).
- Connect the folder to the GitHub repo (it already has one commit on `main`) and push.
- **You review:** the folder layout and the repo on GitHub.

### [x] Step 2 — SQL database in Docker
- `docker-compose.yml` starts PostgreSQL with one command. The SQL scripts run automatically the first time it starts.
- The database is a local practice database, reachable only from your laptop, so it uses a simple fixed password written in `docker-compose.yml`.
- Load the raw CSV into one table, exactly as it is.
- Build four tables linked by `customer_id`, matching the four areas named in the brief: `customers`, `subscriptions`, `transactions`, `support`. Rows that appear twice are removed here.
- Analysis queries: overall churn rate, churn by region, by contract, by plan, by tenure band, and churn against support calls.
- **You review:** the tables and the query results.

### [x] Step 3 — Split the data and benchmark
- Read the data from PostgreSQL into the notebook with one SQL query.
- Split into train (70%), validation (15%) and test (15%), keeping the same churn rate in each part, with a fixed random seed.
- Train the two benchmark models with scikit-learn's default settings on the raw train set: `LogisticRegression()` and `DecisionTreeClassifier()`. Only the minimum is done to make them run (text columns turned into numbers, missing values filled in the simplest way).
- Score both on the **train and validation sets**: precision, recall, F1, accuracy, confusion matrix. The validation numbers are the baseline for step 8. The train/validation gap is our first overfitting check.
- Note: predicting "no churn" for everyone already gives 69.8% accuracy, so we read accuracy next to recall and F1.
- **Findings and decisions:** what the benchmark shows, including any overfitting, and what we will look at in the EDA.
- **You review:** the split sizes and the benchmark table.

### [x] Step 4 — Data understanding (EDA)
- Explore the **train set only**: column types, missing values, distributions, and churn rate for each feature (same style as the old churn notebook).
- Look for data problems: missing values, values that don't make sense, and columns on very different scales.
- Outliers: check every numerical column (box plots and a count of outliers per column). Values that are data errors are fixed; real customers with naturally extreme values are kept, because removing them would hide the most loyal and the most at-risk customers from the model and the dashboard. Rows are never removed from the validation or test sets.
- **Findings and decisions:** a short list of problems found, each with the action step 5 will take, and the patterns that suggest new features for step 6.
- **You review:** the EDA section and the findings list.

### [x] Step 5 — Data cleaning and processing
- Carries out the step 4 decisions. Everything is **learned from the train set only**, then applied to validation and test.
- Actions decided in step 4: divide `monthly_charges` above 600 by 10 (data entry errors); fill `total_charges` from tenure × monthly charges; fill `avg_monthly_data_gb` with the median of the customer's internet service; fill `age` with the train median; label missing `payment_method` as "Unknown".
- One-hot encode the text columns.
- Scale the numeric columns. Gradient descent needs this: when one column is in the thousands and another is between -1 and 1, the weights learn at very different speeds and training is slow or unstable.
- **Findings and decisions:** before/after checks showing each problem is fixed.
- **You review:** the before/after checks and the cleaning code.

### [x] Step 6 — Feature engineering
- Test the simple features that step 4 decided on, each based on a step 4 finding.
- The new features are 0/1 columns, computed from the cleaned (unscaled) data so their rules use real units, and added to the prepared data without scaling.
- Train both models with and without the new features and compare on validation. Keep only what helps. Result: the three features did not help (validation F1 +0.001 for the logistic regression), so they were dropped and the models use the 41 cleaned columns.
- The comparison uses the same default `LogisticRegression()` and `DecisionTreeClassifier()` as the benchmark, so only the features change (tuning is step 7). The default tree overfits, so the features are judged mainly by the logistic regression. The "without features" result also shows how much the cleaning alone improved on the benchmark.
- **Findings and decisions:** which features helped, which we keep.
- **You review:** the feature list and the with/without comparison.

### [x] Step 7 — Modelling, overfitting check and tuning
- **Logistic Regression with mini-batch gradient descent:**
  1. Train `MLPClassifier` with no hidden layer (= logistic regression) with mini-batch gradient descent, batches of 256, one epoch at a time, without regularization.
  2. Check that it reaches about the same scores as scikit-learn's standard `LogisticRegression()`. Plot the train and validation loss after each epoch, and score train and validation.
  3. **Findings and decisions:** is there overfitting? Is the learning rate stable? How many epochs are enough?
  4. If there is overfitting: add L2 regularization, try a few strengths, and keep the one with the best validation F1 and a small train/validation gap.
- **Decision Tree:**
  1. The default tree (no depth limit) already showed overfitting in step 6.
  2. Try `max_depth` from 1 to 15. Each depth is judged at **its own best cutoff** (the cutoff with the highest validation F1), because a small tree gives only a few probability values, so comparing depths at a fixed 0.5 cutoff is misleading.
  3. Plot train and validation F1 for each depth, and keep the depth with the best validation F1 and a small gap.
- **Cutoffs:** try cutoffs from 0.10 to 0.90 (step 0.05) on the validation set and keep the one with the highest F1: for the logistic regression after training, and for the tree at every depth (see above). For the logistic regression, plot precision, recall, F1 and accuracy against the cutoff.
- Compare the two final models on validation, each at its best cutoff, and choose the one with the higher F1 score.
- Save the final model and its cutoff.
- **You review:** the loss curves, the train/validation tables, the cutoff plots and the chosen model.

### [x] Step 8 — Test set evaluation
- Predict on the test set once with the final model, using the cutoff chosen in step 7.
- Score the step 3 benchmark models on the same test set.
- One table: benchmark vs final model (precision, recall, F1, accuracy) and the confusion matrices.
- Check that the final model's test scores are close to its validation scores, which confirms it has not overfit.
- **Findings and decisions:** how much we improved on the benchmark, and why.
- **You review:** the final comparison.

### [x] Step 9 — Model explainability with SHAP
- Same approach as the cardiovascular notebook, applied to the final model:
  - SHAP summary plot on a random sample of 1,000 test customers (seed 42), with 1,000 train customers as the SHAP background.
  - Dependence plots for the two most important numerical columns (the 0/1 columns only have 2 values, already visible in the summary plot).
  - The plots show the real values (months, calls, charges) on the axes, not the scaled values.
- **Findings and decisions:** a short interpretation under each plot, linking what drives churn to business actions.
- Last notebook section: apply the cleaning and the final model to all customers and save the result as one table in PostgreSQL, `customers_scored` (cleaned data, churn probability, predicted churn at the 0.35 cutoff, risk level), for the dashboard.
- Risk levels: **Low** below 0.35 (predicted to stay), **Medium** 0.35 to 0.60, **High** 0.60 or more.
- Known limitation, to mention in the report: scores for customers in the train set are slightly optimistic, because the model has already seen them.
- End of notebook: the summary table of all findings and decisions.
- **You review:** the plots, the interpretation, the saved table and the summary table.

### [x] Step 10 — Dash dashboard
- One page, in one code file. It reads the `customers_scored` table from PostgreSQL with one SQL query, so the Docker container must be running.
- Basic charts only: KPI numbers, bar charts, one line chart and a table.
- Two filters: region and contract type.
- Three KPI cards: number of customers, churn rate, number of high-risk customers.
- Styling with Dash Bootstrap Components (`dash-bootstrap-components`).
- The churn rate charts use the actual churn of the customers. The age groups are the same as in the notebook (up to 30, 30–40, 40–50, 50–60, over 60).
- Charts required by the brief:
  - Churn by customer segment: region and age group.
  - Churn by subscription type: contract and plan.
  - Churn trend. The data has no dates, so this is churn by tenure year (first year, second year, ...), the same view as the notebook. The tenure goes up to 72 months, so 72 months counts as year 6.
- High-risk customer list and KPI: only **current** customers (not churned yet) with a High risk level, because those are the ones the retention team can still contact. The table shows all of them, sorted by churn probability (highest first), 15 rows per page, sortable by any column.
- **You review:** the running dashboard.

### [x] Step 11 — Gradio app
- A simple form with all 21 customer details, pre-filled with a typical train customer (the most common value of each text column and the median of each number; total charges = tenure × monthly charges).
- The notebook saves one file, `models/churn_model.joblib`, with the model, the cutoff and everything the cleaning learned from the train set (age median, data usage medians per internet service, scaler, column list). The app loads it and repeats the same cleaning steps, so a new customer is processed exactly like the train set. A check confirms the app gives the same predictions as the notebook.
- Output: churn probability, the predicted class (using the cutoff chosen in step 7) and the risk level (Low / Medium / High, as in the dashboard).
- Two clickable examples: a real high-risk and a real low-risk test customer.
- **You review:** the running app.

### [x] Step 12 — Report and README
- README: business problem, data dictionary, and how to run everything (Docker, notebook, dashboard, Gradio app).
- One short business report for a non-technical stakeholder: findings and recommendations, following the same findings → decisions story as the notebook. Markdown file `reports/business_report.md`.
- The report has 3 key charts (churn by contract type, churn by tenure year, actual churn by risk level), saved as images in `reports/figures/` by a short cell at the end of the notebook, in the same basic style as the dashboard.
- **You review:** the two documents.
