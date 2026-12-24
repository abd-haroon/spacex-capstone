"""SpaceX launch records dashboard: site dropdown, success pie, payload slider and scatter chart.

Run with:  pip install dash pandas plotly  &&  python spacex-dash-app.py
"""
import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, dcc, html

URL = ("https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/"
       "IBM-DS0321EN-SkillsNetwork/datasets/spacex_launch_dash.csv")
spacex_df = pd.read_csv(URL)
PAYLOAD = "Payload Mass (kg)"
SITES = sorted(spacex_df["Launch Site"].unique())
SITE_COLORS = dict(zip(SITES, ["#2a78d6", "#1baf7a", "#eda100", "#4a3aa7"]))
OUTCOME_COLORS = {"Landed": "#2a78d6", "Did not land": "#eb6834"}
BOOSTER_COLORS = dict(zip(["v1.0", "v1.1", "FT", "B4", "B5"],
                          ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#4a3aa7"]))

app = Dash(__name__)
app.layout = html.Div(style={"fontFamily": "Arial, sans-serif", "margin": "16px 32px"}, children=[
    html.H1("SpaceX Launch Records Dashboard", style={"textAlign": "center", "color": "#1d2b4a", "fontSize": 30}),
    dcc.Dropdown(id="site-dropdown", value="ALL", searchable=True, placeholder="Select a launch site",
                 options=[{"label": "All Sites", "value": "ALL"}] + [{"label": s, "value": s} for s in SITES]),
    dcc.Graph(id="success-pie-chart", style={"height": "390px"}),
    html.P("Payload range (kg):"),
    dcc.RangeSlider(id="payload-slider", min=0, max=10000, step=1000, value=[0, 10000],
                    marks={i: f"{i:,}" for i in range(0, 10001, 2500)}),
    dcc.Graph(id="success-payload-scatter-chart", style={"height": "390px"}),
])


@app.callback(Output("success-pie-chart", "figure"), Input("site-dropdown", "value"))
def update_pie(site):
    if site == "ALL":
        fig = px.pie(spacex_df, values="class", names="Launch Site", color="Launch Site",
                     color_discrete_map=SITE_COLORS, title="Successful landings by launch site")
    else:
        d = spacex_df[spacex_df["Launch Site"] == site]["class"].map({1: "Landed", 0: "Did not land"})
        fig = px.pie(names=d, color=d, color_discrete_map=OUTCOME_COLORS, title=f"Landing outcomes at {site}")
    return fig.update_traces(textinfo="percent+value", textfont_size=15, marker_line={"color": "white", "width": 2})


@app.callback(Output("success-payload-scatter-chart", "figure"),
              Input("site-dropdown", "value"), Input("payload-slider", "value"))
def update_scatter(site, payload):
    d = spacex_df[spacex_df[PAYLOAD].between(*payload)]
    if site != "ALL":
        d = d[d["Launch Site"] == site]
    where = "all sites" if site == "ALL" else site
    fig = px.scatter(d, x=PAYLOAD, y="class", color="Booster Version Category", color_discrete_map=BOOSTER_COLORS,
                     category_orders={"Booster Version Category": list(BOOSTER_COLORS)},
                     title=f"Payload and landing outcome, {where}")
    fig.update_yaxes(tickvals=[0, 1], range=[-0.25, 1.25])
    return fig.update_traces(marker={"size": 12, "line": {"color": "white", "width": 1}})


if __name__ == "__main__":
    app.run(port=8050)
