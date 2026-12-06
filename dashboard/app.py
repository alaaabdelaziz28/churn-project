"""Customer churn dashboard.

Reads the scored customers from PostgreSQL (the customers_scored table that
the notebook saves) and shows the churn rate by segment, by subscription type
and by tenure, plus the list of current high-risk customers.

Run it from the project folder (the database must be running):
    python dashboard/app.py
then open http://127.0.0.1:8050 in the browser.
"""

import pandas as pd
import plotly.express as px
import dash_bootstrap_components as dbc
from dash import Dash, dcc, html, dash_table, Input, Output
from sqlalchemy import create_engine

# ------------------------------------------------------------------ data
engine = create_engine("postgresql+psycopg2://churn:churn@localhost:5432/churn")
customers = pd.read_sql("SELECT * FROM customers_scored", engine)

# 1 = churned, 0 = stayed, so the mean of this column is the churn rate
customers["churned"] = (customers["churn"] == "Yes").astype(int)

# age groups for the chart
# (the missing ages were filled with the median, 42, so they are in the 41-50 group)
customers["age_group"] = pd.cut(
    customers["age"], bins=[17, 30, 40, 50, 60, 90],
    labels=["up to 30", "31-40", "41-50", "51-60", "over 60"])

# the same tenure years as in the notebook: year 1 = less than 12 months, year 2 = 12 to 23 months, ...
# the tenure goes up to 72 months, so 72 months counts as year 6 (60 to 72 months)
customers["tenure_year"] = customers["tenure_months"].clip(upper=71) // 12 + 1

# the churn probability in %, for the high-risk table
customers["churn_probability_pct"] = (customers["churn_probability"] * 100).round(1)

# the order of the bars in the charts
ORDER = {
    "contract_type": ["Month-to-month", "One year", "Two year"],
    "plan_type": ["Basic", "Standard", "Premium"],
    "age_group": ["up to 30", "31-40", "41-50", "51-60", "over 60"],
}


def churn_chart(data, column, title):
    # a bar chart of the churn rate for each value of the column (hover a bar to see the customers)
    table = data.groupby(column, observed=True)["churned"].agg(["mean", "count"]).reset_index()
    fig = px.bar(table, x=column, y="mean", title=title, text_auto=".1%",
                 hover_data={"mean": ":.1%", "count": True}, category_orders=ORDER,
                 labels={"mean": "churn rate", "count": "customers"})
    fig.update_xaxes(title_text="")
    fig.update_yaxes(tickformat=".0%")
    return fig


def kpi_card(title, value_id):
    return dbc.Card(dbc.CardBody([
        html.Div(title, className="text-muted small"),
        html.H2(id=value_id, className="mb-0"),
    ]))


# ------------------------------------------------------------------ layout
app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP], title="Churn dashboard")

region_options = ["All"] + sorted(customers["region"].unique())
contract_options = ["All", "Month-to-month", "One year", "Two year"]

table_columns = [
    {"name": "Customer", "id": "customer_id"},
    {"name": "Region", "id": "region"},
    {"name": "Contract", "id": "contract_type"},
    {"name": "Plan", "id": "plan_type"},
    {"name": "Tenure (months)", "id": "tenure_months"},
    {"name": "Monthly charges", "id": "monthly_charges"},
    {"name": "Support calls (6 months)", "id": "support_calls_6m"},
    {"name": "Churn probability (%)", "id": "churn_probability_pct"},
]

app.layout = dbc.Container([
    html.H1("Customer churn dashboard", className="mt-4"),
    html.P("Churn rates use the customers' actual churn. The risk level comes from the churn model. "
           "Hover a bar or point to see how many customers it is based on.",
           className="text-muted"),

    # filters
    dbc.Row([
        dbc.Col([html.Label("Region"),
                 dcc.Dropdown(region_options, "All", id="region", clearable=False)], md=3),
        dbc.Col([html.Label("Contract type"),
                 dcc.Dropdown(contract_options, "All", id="contract", clearable=False)], md=3),
    ], className="mb-4"),

    # KPI cards
    dbc.Row([
        dbc.Col(kpi_card("All customers (incl. churned)", "kpi-customers"), md=4),
        dbc.Col(kpi_card("Churn rate", "kpi-churn-rate"), md=4),
        dbc.Col(kpi_card("High-risk current customers", "kpi-high-risk"), md=4),
    ], className="mb-4"),

    # churn by customer segment
    dbc.Row([
        dbc.Col(dcc.Graph(id="chart-region"), md=6),
        dbc.Col(dcc.Graph(id="chart-age"), md=6),
    ]),

    # churn by subscription type
    dbc.Row([
        dbc.Col(dcc.Graph(id="chart-contract"), md=6),
        dbc.Col(dcc.Graph(id="chart-plan"), md=6),
    ]),

    # churn trend over the tenure
    dbc.Row([dbc.Col(dcc.Graph(id="chart-tenure"))]),

    # high-risk customer list
    html.H4("High-risk current customers", className="mt-4"),
    html.P("Customers who haven't churned yet with a High risk level (churn probability 60% or more), "
           "highest probability first. Click a column name to sort. Almost all of them have a "
           "month-to-month contract, so the table is short or empty for one and two year contracts.",
           className="text-muted"),
    dash_table.DataTable(
        id="high-risk-table",
        columns=table_columns,
        page_size=15,
        sort_action="native",
        style_table={"overflowX": "auto"},
    ),
])


# ------------------------------------------------------------------ callback
@app.callback(
    Output("kpi-customers", "children"),
    Output("kpi-churn-rate", "children"),
    Output("kpi-high-risk", "children"),
    Output("chart-region", "figure"),
    Output("chart-age", "figure"),
    Output("chart-contract", "figure"),
    Output("chart-plan", "figure"),
    Output("chart-tenure", "figure"),
    Output("high-risk-table", "data"),
    Input("region", "value"),
    Input("contract", "value"),
)
def update_dashboard(region, contract):
    # apply the filters
    data = customers
    if region != "All":
        data = data[data["region"] == region]
    if contract != "All":
        data = data[data["contract_type"] == contract]

    # the current customers (not churned yet) with a High risk level
    high_risk = data[(data["churn"] == "No") & (data["risk_level"] == "High")]
    high_risk = high_risk.sort_values("churn_probability", ascending=False)

    # KPI cards
    kpi_customers = f"{len(data):,}"
    kpi_churn_rate = f"{data['churned'].mean():.1%}"
    kpi_high_risk = f"{len(high_risk):,}"

    # bar charts
    fig_region = churn_chart(data, "region", "Churn rate by region")
    fig_age = churn_chart(data, "age_group", "Churn rate by age group")
    fig_contract = churn_chart(data, "contract_type", "Churn rate by contract type")
    fig_plan = churn_chart(data, "plan_type", "Churn rate by plan type")

    # line chart: churn rate by tenure year
    tenure_table = data.groupby("tenure_year")["churned"].agg(["mean", "count"]).reset_index()
    fig_tenure = px.line(tenure_table, x="tenure_year", y="mean", markers=True,
                         title="Churn trend: churn rate by tenure year",
                         hover_data={"mean": ":.1%", "count": True},
                         labels={"mean": "churn rate", "count": "customers",
                                 "tenure_year": "tenure year (1 = less than 12 months with the company)"})
    fig_tenure.update_yaxes(tickformat=".0%", rangemode="tozero")

    table_data = high_risk[[column["id"] for column in table_columns]].to_dict("records")

    return (kpi_customers, kpi_churn_rate, kpi_high_risk,
            fig_region, fig_age, fig_contract, fig_plan, fig_tenure, table_data)


if __name__ == "__main__":
    app.run()
