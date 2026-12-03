"""Reusable Plotly visualization helpers for SOLARWATCH."""

import plotly.express as px


def daily_activity_line_chart(daily_analysis_df):
    """Build the daily flare/CME/storm trend chart."""
    return px.line(
        daily_analysis_df,
        x="Date",
        y=["Solar Flares", "CMEs", "Geomagnetic Storms"],
        markers=True,
        title="Daily Solar Activity Comparison",
    )


def activity_distribution_chart(dataframe, x_column, title):
    """Build a bar chart for a categorical activity distribution."""
    return px.bar(
        dataframe,
        x=x_column,
        title=title,
    )
