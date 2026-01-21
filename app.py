
import pandas as pd
import dash
from dash import html, dcc
from dash.dependencies import Input, Output
import plotly.express as px

# Create app
app = dash.Dash(__name__)
app.config.suppress_callback_exceptions = True

# Read the wildfire data
df = pd.read_csv(
    "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/"
    "IBMDeveloperSkillsNetwork-DV0101EN-SkillsNetwork/Data%20Files/Historical_Wildfires.csv"
)

# Extract year and month from the date column
df["Month"] = pd.to_datetime(df["Date"]).dt.month_name()
df["Year"] = pd.to_datetime(df["Date"]).dt.year

# Month order for correct plotting order
MONTH_ORDER = [
    "January","February","March","April","May","June",
    "July","August","September","October","November","December"
]

# Dropdown options for years
year_list = sorted(df["Year"].dropna().unique())
year_options = [{"label": str(y), "value": int(y)} for y in year_list]

# Layout
app.layout = html.Div(
    children=[
        html.H1(
            "Australia Wildfire Dashboard",
            style={"textAlign": "center", "color": "#503D36", "fontSize": 26},
        ),

        html.Div(
            children=[
                html.H2("Select Region:", style={"marginTop": "10px"}),

                dcc.RadioItems(
                    [
                        {"label": "New South Wales", "value": "NSW"},
                        {"label": "Northern Territory", "value": "NT"},
                        {"label": "Queensland", "value": "QLD"},
                        {"label": "South Australia", "value": "SA"},
                        {"label": "Tasmania", "value": "TAS"},
                        {"label": "Victoria", "value": "VIC"},
                        {"label": "Western Australia", "value": "WA"},
                    ],
                    value="NSW",
                    id="region-radio",
                    inline=True,
                ),

                html.Div(
                    children=[
                        html.H2(
                            "Select Year:",
                            style={"marginTop": "20px"},
                        ),
                        dcc.Dropdown(
                            id="year-dropdown",
                            options=year_options,
                            value=year_list[0] if year_list else None,
                            placeholder="Select a year",
                            clearable=False,
                        ),
                    ]
                ),

                # Output graphs
                html.Div(
                    children=[
                        dcc.Graph(id="pie-chart"),
                        dcc.Graph(id="bar-chart"),
                    ],
                    style={"display": "flex", "flexDirection": "row"},
                ),
            ]
        ),
    ]
)

# Callback
@app.callback(
    [Output("pie-chart", "figure"),
     Output("bar-chart", "figure")],
    [Input("region-radio", "value"),
     Input("year-dropdown", "value")]
)
def reg_year_display(input_region, input_year):
    region_data = df[df["Region"] == input_region]
    y_r_data = region_data[region_data["Year"] == input_year]

    # Plot 1 - Monthly Average Estimated Fire Area (Pie)
    est_data = (
        y_r_data.groupby("Month", as_index=False)["Estimated_fire_area"]
        .mean()
        .rename(columns={"Estimated_fire_area": "Avg_Estimated_Fire_Area"})
    )
    fig1 = px.pie(
        est_data,
        names="Month",
        values="Avg_Estimated_Fire_Area",
        title=f"{input_region} : Monthly Average Estimated Fire Area in year {input_year}",
        category_orders={"Month": MONTH_ORDER},
    )

    # Plot 2 - Monthly Average Count of Pixels (Bar)
    veg_data = (
        y_r_data.groupby("Month", as_index=False)["Count"]
        .mean()
        .rename(columns={"Count": "Avg_Count"})
    )
    fig2 = px.bar(
        veg_data,
        x="Month",
        y="Avg_Count",
        title=f"{input_region} : Average Count of Pixels for Presumed Vegetation Fires in year {input_year}",
        category_orders={"Month": MONTH_ORDER},
    )

    return fig1, fig2


if __name__ == "__main__":
    app.run(debug=True)





