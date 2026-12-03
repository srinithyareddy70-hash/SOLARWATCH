"""Statistical helpers used by the SOLARWATCH dashboard."""

def daily_activity_totals(daily_analysis_df):
    """Return a copy of daily data with a combined Total Activity column."""
    result = daily_analysis_df.copy()
    result["Total Activity"] = (
        result["Solar Flares"]
        + result["CMEs"]
        + result["Geomagnetic Storms"]
    )
    return result


def activity_summary(daily_analysis_df):
    """Return basic summary values for the daily activity dataframe."""
    totals = daily_analysis_df["Total Activity"]
    return {
        "average_daily_activity": float(totals.mean()) if not totals.empty else 0.0,
        "maximum_daily_activity": int(totals.max()) if not totals.empty else 0,
        "active_days": int((totals > 0).sum()),
    }
