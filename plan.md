# Customer Churn Project: Agreed Decisions

The decisions agreed during the project, to explain and defend the choices. The steps themselves are listed in the [README](README.md#project-workflow), and the notebook explains each decision with the finding behind it.

## Data and method

| Topic | Decision |
|---|---|
| SQL | PostgreSQL in a Docker container, with 4 tables linked by `customer_id` (customers, subscriptions, transactions, support). The 60 duplicated rows are removed in the database |
| Split | Train 70% / validation 15% / test 15%, stratified, seed 42. No cross-validation: 9,000 customers in the validation and test sets are enough for stable scores. The test set is used only once, at the end |
| Benchmark | Default `LogisticRegression()` and `DecisionTreeClassifier()` on the raw data, with only one hot encoding and missing values filled with 0 |
| EDA | On the train set only |
| Cleaning | Learned from the train set, applied to all 3 sets: monthly charges above 600 divided by 10 (data entry errors); missing total charges = tenure × monthly charges; missing data usage = median of the internet service; missing age = median; missing payment method = "Unknown". Natural outliers are kept, and no customer is removed |
| Processing | One hot encoding with one 0/1 column for every category (so each category keeps its own name in the SHAP plot and the app; the logistic regression gives almost the same predictions either way); numerical columns scaled with `StandardScaler`. Both models use the same prepared data (the tree doesn't need scaling, but it doesn't change its splits) |
| Feature engineering | 3 yes/no features tested with the logistic regression; dropped because they didn't help |
| Models | Logistic regression and decision tree only: 2 simple models I can fully explain (one weight per column / yes-no rules), tuned and checked properly |
| Metrics | Precision, recall, F1, accuracy and confusion matrix only (the loss is only used for the training curves) |
| Overfitting | Every model is scored on the train and validation sets. Logistic regression: L2 regularization only if overfitting is found (it wasn't). Decision tree: `max_depth` from 1 to 15 |
| Cutoff | Cutoffs from 0.10 to 0.90 tried on the validation set, keeping the highest F1; each tree depth is judged at its own best cutoff |
| Final model | Highest validation F1: the logistic regression with the cutoff 0.35 |
| SHAP | Summary plot and dependence plots for the 2 most important numerical columns, on 1,000 test customers with 1,000 train customers as the background, with real values on the axes |
| Risk levels | Low below 0.35 (predicted to stay), Medium 0.35 to 0.60, High 0.60 or more |
| Reproducibility | Sorted SQL query, seed 42 for every random step, pinned package versions |

## Logistic regression with mini-batch gradient descent

- **The model:** `MLPClassifier(hidden_layer_sizes=(), solver="sgd", batch_size=256, learning_rate_init=0.1, momentum=0, alpha=0)`. A neural network with no hidden layer is exactly a logistic regression. scikit-learn's `LogisticRegression` has no mini-batch gradient descent, and `SGDClassifier` updates the weights after every single customer, so this is the scikit-learn option with a real batch size.
- **Batch size 256:** about 165 weight updates per pass over the 42,000 train customers, enough to learn quickly without very noisy updates.
- **Learning rate 0.1, 50 epochs:** the loss curves of the train and validation sets show when the model stops improving or starts to overfit.
- **Check:** it reaches about the same best F1 as scikit-learn's standard `LogisticRegression()` (0.615 vs 0.616).
- The decision tree is not trained with gradient descent: a tree is built by choosing the best splits, and its overfitting is controlled by limiting its depth.

## Deliverables

| Topic | Decision |
|---|---|
| Notebook | One notebook with all the analysis, cleaning and modelling code, written in my own words. Each section ends with its findings and the decisions taken from them |
| Charts | Basic charts only: bar charts, histograms, box plots, line charts, tables and confusion matrices |
| Dashboard | Dash + Plotly + Dash Bootstrap Components, one page, reading the `customers_scored` table: KPI cards, churn by region, age group, contract, plan and tenure year, filters for region and contract type, and the list of current High risk customers |
| Gradio app | All 21 customer details pre-filled with a typical customer, 2 real example customers, and the result: probability, prediction and risk level. It repeats the notebook's cleaning, so it gives the same predictions |
| Business report | Markdown, for a non-technical reader, with 3 charts |
| GitHub | One commit per main step. The course PDF and the old reference notebooks are not pushed |
