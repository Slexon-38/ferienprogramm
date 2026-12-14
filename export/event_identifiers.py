
import hashlib
import json
import pandas as pd


IDENTITY_FIELDS = [
    "Nr.",
    "title",
    "start_date",
    "end_date",
    "start_time",
    "end_time",
    "location",
]


def normalize_value(value):
    """Werte für die ID-Bildung vereinheitlichen."""
    if pd.isna(value):
        return ""

    return " ".join(
        str(value).strip().lower().split()
    )


def create_public_id(row):
    """Reproduzierbare Kennung einer Veranstaltung."""

    identity = {
        field: normalize_value(row[field])
        for field in IDENTITY_FIELDS
    }

    serialized = json.dumps(
        identity,
        ensure_ascii=False,
        sort_keys=True
    )

    digest = hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()[:16]

    return f"FERIEN-{digest}"
