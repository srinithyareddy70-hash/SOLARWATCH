
import requests

from config import NASA_API


def fetch_nasa_data(event_type, start_date, end_date):
    url = f"{NASA_API}/{event_type}"

    params = {
        "startDate": start_date.isoformat(),
        "endDate": end_date.isoformat()
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        if isinstance(data, list):
            return data

        return []

    except requests.RequestException as error:
        print(f"NASA API error: {error}")
        return []
