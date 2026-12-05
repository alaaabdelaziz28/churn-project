"""Customer churn dashboard.

Reads the scored customers from PostgreSQL (the customers_scored table that
the notebook saves) and shows the churn rate by segment, by subscription type
and by tenure, plus the list of current high-risk customers.

Run it from the project folder (the database must be running):
    python dashboard/app.py
then open http://127.0.0.1:8050 in the browser.
"""

import pandas as pd
import plotly.graph_objects as go
import dash_bootstrap_components as dbc
from dash import Dash, dcc, html, dash_table, Input, Output
from sqlalchemy import create_engine

# ------------------------------------------------------------------ data
engine = create_engine("postgresql+psycopg2://churn:churn@localhost:5432/churn")
customers = pd.read_sql("SELECT * FROM customers_scored", engine)

# 1 = churned, 0 = stayed, so the mean of this column is the churn rate
customers["churned"] = (customers["churn"] == "Yes").astype(int)

# the same age groups as in the notebook
customers["age_group"] = pd.cut(
    customers["age"], bins=[17, 30, 40, 50, 60, 90],
    labels=["up to 30", "31-40", "41-50", "51-60", "over 60"])

# the same tenure years as in the notebook: year 1 = less than 12 months, year 2 = 12 to 23 months, ...
# the tenure goes up to 72 months, so 72 months counts as year 6 (60 to 72 months)
customers["tenure_year"] = customers["tenure_months"].clip(upper=71) // 12 + 1

# the churn probability in %, for the high-risk table
customers["churn_probability_pct"] = (customers["churn_probability"] * 100).round(1)

# ------------------------------------------------------------------ chart style
BLUE = "#2a78d6"        # the one color for all the charts (each chart has one series)
TEXT = "#0b0b0b"
TEXT_LIGHT = "#52514e"
GRID = "#e8e7e3"


def churn_rate_by(data, column, order=None):
    """Churn rate and number of customers for each value of a column."""
    table = data.groupby(column, observed=True)["churned"].agg(["mean", "count"])
    if order is not None:
        table = table.reindex([value for value in order if value in table.index])
    return table


def bar_chart(table, title):
    """A simple bar chart of the churn rate, with the number of customers in the tooltip."""
    fig = go.Figure(go.Bar(
        x=table.index.astype(str),
        y=table["mean"],
        customdata=table["count"],
        marker=dict(color=BLUE, cornerradius=4),
        width=0.45,
        text=[f"{rate:.1%}" for rate in table["mean"]],
        textposition="outside",
        textfont=dict(color=TEXT, size=12),
        cliponaxis=False,
        hovertemplate="%{x}<br>Churn rate: %{y:.1%}<br>Customers: %{customdata:,}<extra></extra>",
    ))
    return style_figure(fig, title)


def style_figure(fig, title):
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color=TEXT)),
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(color=TEXT_LIGHT),
        margin=dict(l=50, r=20, t=50, b=40),
        height=320,
    )
    fig.update_yaxes(tickformat=".0%", gridcolor=GRID, gridwidth=1, zeroline=False, rangemode="tozero")
    fig.update_xaxes(showgrid=False, linecolor=GRID)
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
        style_cell={"fontFamily": "system-ui, sans-serif", "fontSize": "14px",
                    "padding": "6px", "textAlign": "left"},
        style_header={"fontWeight": "bold", "backgroundColor": "#f4f4f2",
                      "whiteSpace": "normal", "height": "auto"},
    ),
    html.Div(className="mb-5"),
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
    region_table = churn_rate_by(data, "region").sort_values("mean", ascending=False)
    fig_region = bar_chart(region_table, "Churn rate by region")
    fig_age = bar_chart(churn_rate_by(data, "age_group"), "Churn rate by age group")
    fig_contract = bar_chart(churn_rate_by(data, "contract_type", ["Month-to-month", "One year", "Two year"]),
                             "Churn rate by contract type")
    fig_plan = bar_chart(churn_rate_by(data, "plan_type", ["Basic", "Standard", "Premium"]),
                         "Churn rate by plan type")

    # line chart: churn rate by tenure year
    tenure_table = churn_rate_by(data, "tenure_year")
    fig_tenure = go.Figure(go.Scatter(
        x=tenure_table.index,
        y=tenure_table["mean"],
        customdata=tenure_table["count"],
        mode="lines+markers",
        line=dict(color=BLUE, width=2),
        marker=dict(color=BLUE, size=9),
        hovertemplate="Year %{x}<br>Churn rate: %{y:.1%}<br>Customers: %{customdata:,}<extra></extra>",
    ))
    style_figure(fig_tenure, "Churn trend: churn rate by tenure year")
    fig_tenure.update_xaxes(title="tenure year (1 = less than 12 months with the company)", dtick=1)
    fig_tenure.update_layout(margin=dict(b=60))

    table_data = high_risk[[column["id"] for column in table_columns]].to_dict("records")

    return (kpi_customers, kpi_churn_rate, kpi_high_risk,
            fig_region, fig_age, fig_contract, fig_plan, fig_tenure, table_data)


if __name__ == "__main__":
    app.run(debug=False)
