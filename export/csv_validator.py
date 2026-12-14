
import pandas as pd


def validate_export(df):
    """
    Prüft die Qualität der exportierten
    Veranstaltungsdaten.

    Rückgabe:
        errors: Liste kritischer Fehler
        warnings: Liste von Warnungen
    """

    errors = []
    warnings = []

    # IDs prüfen
    if df["event_id"].isna().any():
        errors.append("Veranstaltungs-IDs fehlen.")

    if df["event_id"].duplicated().any():
        errors.append("Doppelte Veranstaltungs-IDs gefunden.")

    # Titel prüfen
    for index, row in df.iterrows():
        event_id = row["event_id"]

        if pd.isna(row["title"]) or not str(row["title"]).strip():
            errors.append(
                f"{event_id}: Veranstaltungstitel fehlt."
            )

        # Datum prüfen
        start = pd.to_datetime(
            row["start_date"],
            errors="coerce"
        )

        end = pd.to_datetime(
            row["end_date"],
            errors="coerce"
        )

        if pd.isna(start) or pd.isna(end):
            errors.append(
                f"{event_id}: Ungültiges Datum."
            )
        elif start > end:
            errors.append(
                f"{event_id}: Beginn liegt nach dem Ende."
            )

        # Uhrzeit prüfen
        start_time = str(row["start_time"])
        end_time = str(row["end_time"])

        if start_time not in ["", "nan"] and end_time not in ["", "nan"]:
            try:
                start_t = pd.to_datetime(
                    start_time,
                    format="%H:%M"
                )
                end_t = pd.to_datetime(
                    end_time,
                    format="%H:%M"
                )

                if start_t >= end_t:
                    errors.append(
                        f"{event_id}: Ungültiger Zeitraum."
                    )

            except ValueError:
                errors.append(
                    f"{event_id}: Ungültige Uhrzeit."
                )
        else:
            warnings.append(
                f"{event_id}: Uhrzeit fehlt."
            )

        # Altersgrenzen prüfen
        min_age = pd.to_numeric(
            row["min_age"],
            errors="coerce"
        )

        max_age = pd.to_numeric(
            row["max_age"],
            errors="coerce"
        )

        if pd.notna(min_age) and pd.notna(max_age):
            if min_age > max_age:
                errors.append(
                    f"{event_id}: Altersgrenzen vertauscht."
                )
        else:
            warnings.append(
                f"{event_id}: Altersangaben unvollständig."
            )

        # Teilnehmerzahl prüfen
        capacity = pd.to_numeric(
            row["capacity"],
            errors="coerce"
        )

        if pd.notna(capacity):
            if capacity <= 0:
                errors.append(
                    f"{event_id}: Teilnehmerzahl ungültig."
                )
        else:
            warnings.append(
                f"{event_id}: Teilnehmerzahl fehlt."
            )

        # Preis prüfen
        price = pd.to_numeric(
            row["price"],
            errors="coerce"
        )

        if pd.notna(price):
            if price < 0:
                errors.append(
                    f"{event_id}: Negativer Preis."
                )
        else:
            warnings.append(
                f"{event_id}: Preis fehlt."
            )

        # Veranstaltungsort prüfen
        if pd.isna(row["location"]) or not str(row["location"]).strip():
            warnings.append(
                f"{event_id}: Veranstaltungsort fehlt."
            )

    return errors, warnings
