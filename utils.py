"""Small shared utility functions for SOLARWATCH."""

def safe_list(value):
    """Return a list when a NASA field is list-like, otherwise an empty list."""
    return value if isinstance(value, list) else []


def safe_text(value, fallback="N/A"):
    """Return a readable fallback for missing or empty values."""
    return fallback if value is None or value == "" else str(value)
