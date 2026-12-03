"""Data cleaning and transformation helpers for SOLARWATCH."""

def count_events_by_day(solar_flares, cmes, storms, start_date, end_date):
    """Return daily counts for NASA DONKI flare, CME, and storm records."""
    import pandas as pd

    daily_rows = []
    for date in pd.date_range(start=start_date, end=end_date, freq="D"):
        date_string = date.strftime("%Y-%m-%d")
        flare_count = sum(
            1 for flare in solar_flares
            if (flare.get("beginTime") or "").startswith(date_string)
        )
        cme_count = sum(
            1 for cme in cmes
            if (cme.get("startTime") or "").startswith(date_string)
        )
        storm_count = sum(
            1 for storm in storms
            if (storm.get("startTime") or "").startswith(date_string)
        )
        daily_rows.append({
            "Date": date_string,
            "Solar Flares": flare_count,
            "CMEs": cme_count,
            "Geomagnetic Storms": storm_count,
        })
    return pd.DataFrame(daily_rows)


def classify_solar_activity(total):
    """Classify a day's total solar activity using SOLARWATCH thresholds."""
    if total <= 2:
        return "Low Activity"
    if total <= 5:
        return "Moderate Activity"
    return "High Activity"


def classify_cme_speed(speed):
    """Classify CME speed in km/s using SOLARWATCH thresholds."""
    if speed >= 1000:
        return "High"
    if speed >= 500:
        return "Moderate"
    return "Low"
