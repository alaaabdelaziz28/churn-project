"""Customer churn prediction app.

Enter a customer's details and get the churn probability, the predicted class
and the risk level from the final model of the notebook.

Run it from the project folder:
    python gradio_app/app.py
then open http://127.0.0.1:7860 in the browser.
"""

from pathlib import Path

import joblib
import pandas as pd
import gradio as gr

# ------------------------------------------------------------------ the saved model
# the notebook saved the model, its cutoff and what the cleaning learned from the train set
MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "churn_model.joblib"
saved = joblib.load(MODEL_PATH)

model = saved["model"]
cutoff = saved["cutoff"]
age_median = saved["age_median"]
data_median_by_service = saved["data_median_by_service"]
scaler = saved["scaler"]
num_cols = saved["num_cols"]
columns = saved["columns"]


# ------------------------------------------------------------------ preparing a customer
def clean(data):
    # the same 5 cleaning steps as the notebook (section 5)
    data = data.copy()

    # 1. fix the monthly charges that are 10 times too high
    too_high = data["monthly_charges"] > 600
    data.loc[too_high, "monthly_charges"] = data.loc[too_high, "monthly_charges"] / 10

    # 2. missing total charges = tenure x monthly charges
    data["total_charges"] = data["total_charges"].fillna(data["tenure_months"] * data["monthly_charges"])

    # 3. missing data usage = the median of the customer's internet service
    service_median = data["internet_service"].map(data_median_by_service)
    data["avg_monthly_data_gb"] = data["avg_monthly_data_gb"].fillna(service_median)

    # 4. missing age = the median age
    data["age"] = data["age"].fillna(age_median)

    # 5. missing payment method = a new category "Unknown"
    data["payment_method"] = data["payment_method"].fillna("Unknown")

    return data


def prepare(data):
    # cleaning, one hot encoding and scaling, exactly like the train set
    data = clean(data)
    data = pd.get_dummies(data, dtype=int)
    data = data.reindex(columns=columns, fill_value=0)  # the same columns as the train set
    data[num_cols] = scaler.transform(data[num_cols])
    return data


# ------------------------------------------------------------------ the form
# the 21 customer details, in the same order as in the notebook
DETAILS = [
    "gender", "age", "region", "partner", "dependents", "tenure_months", "contract_type",
    "plan_type", "internet_service", "has_promo", "avg_monthly_data_gb", "avg_monthly_call_minutes",
    "avg_monthly_sms", "usage_change_3m", "payment_method", "monthly_charges", "total_charges",
    "roaming_charges", "late_payments_12m", "support_calls_6m", "dropped_calls_3m",
]


def predict(*values):
    # values = the 21 details from the form, in the order of DETAILS
    customer = pd.DataFrame([values], columns=DETAILS)

    # an empty number box becomes NaN, a missing value like in the data, so the cleaning can fill it
    customer[num_cols] = customer[num_cols].astype(float)

    ready = prepare(customer)
    if ready.isna().any(axis=None):
        return "Please fill in all the numbers", "", ""

    # rounded like the scores saved for the dashboard, so the risk level is the same
    probability = round(model.predict_proba(ready)[0, 1], 4)

    if probability >= cutoff:
        prediction = "Will churn"
    else:
        prediction = "Will stay"

    if probability >= 0.60:
        risk_level = "High"
    elif probability >= cutoff:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    return f"{probability:.2%}", prediction, risk_level


# the default values are a typical customer from the cleaned train set:
# the most common value of each text column and the median of each number
# (total charges = tenure x monthly charges = 23 x 263.7)
inputs = [
    gr.Dropdown(["Female", "Male"], value="Female", label="Gender"),
    gr.Number(value=42, minimum=0, label="Age"),
    gr.Dropdown(["Alexandria", "Cairo", "Canal", "Delta", "Giza", "Upper Egypt"], value="Cairo", label="Region"),
    gr.Dropdown(["No", "Yes"], value="No", label="Partner"),
    gr.Dropdown(["No", "Yes"], value="No", label="Dependents"),
    gr.Number(value=23, minimum=1, maximum=72, label="Tenure (months, 1 to 72)"),
    gr.Dropdown(["Month-to-month", "One year", "Two year"], value="Month-to-month", label="Contract type"),
    gr.Dropdown(["Basic", "Standard", "Premium"], value="Standard", label="Plan type"),
    gr.Dropdown(["DSL", "Fiber", "Mobile data only", "No internet"], value="Mobile data only", label="Internet service"),
    gr.Dropdown(["No", "Yes"], value="No", label="Has a promo"),
    gr.Number(value=10.4, minimum=0, label="Average monthly data (GB)"),
    gr.Number(value=295, minimum=0, label="Average monthly call minutes"),
    gr.Number(value=35, minimum=0, label="Average monthly SMS"),
    gr.Number(value=0.0, minimum=-1, maximum=1, label="Usage change in the last 3 months (-0.2 = dropped by 20%)"),
    gr.Dropdown(["Bank transfer", "Cash", "Credit card", "Mobile wallet"], value="Cash", label="Payment method"),
    gr.Number(value=263.7, minimum=0, label="Monthly charges"),
    gr.Number(value=6065.1, minimum=0, label="Total charges"),
    gr.Number(value=0.0, minimum=0, label="Roaming charges"),
    gr.Number(value=0, minimum=0, label="Late payments (last 12 months)"),
    gr.Number(value=1, minimum=0, label="Support calls (last 6 months)"),
    gr.Number(value=1, minimum=0, label="Dropped calls (last 3 months)"),
]

outputs = [
    gr.Textbox(label="Churn probability"),
    gr.Textbox(label="Prediction (churn if 35% or more)"),
    gr.Textbox(label="Risk level (Low below 35%, Medium 35% to 60%, High 60% or more)"),
]

# 2 real customers from the test set: TC-016743 (high risk, churned) and TC-046396 (low risk, stayed)
examples = [
    ["Male", 63, "Alexandria", "Yes", "No", 9, "Month-to-month", "Basic", "Fiber", "No",
     10.9, 106, 44, -0.597, "Credit card", 168.92, 1555.86, 0.0, 1, 3, 1],
    ["Male", 41, "Delta", "No", "No", 29, "Two year", "Basic", "Fiber", "No",
     2.9, 266, 45, 0.475, "Bank transfer", 102.75, 3094.36, 0.0, 0, 1, 4],
]

app = gr.Interface(
    fn=predict,
    inputs=inputs,
    outputs=outputs,
    examples=examples,
    title="Customer churn prediction",
    description="Enter the customer's details (a typical customer is already filled in) and click Submit. "
                "The model is the logistic regression from the notebook.",
    flagging_mode="never",
)

if __name__ == "__main__":
    app.launch()
