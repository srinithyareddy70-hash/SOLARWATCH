
from datetime import datetime, timedelta, timezone

# NASA DONKI API
NASA_API = "https://ccmc.gsfc.nasa.gov/DONKI-API/get"

# Analysis period
END_DATE = datetime.now(timezone.utc).date()

DEFAULT_DAYS = 7

ANALYSIS_OPTIONS = [7, 15, 30]


def get_date_range(selected_days):
    start_date = END_DATE - timedelta(days=selected_days - 1)
    return start_date, END_DATE
