
import pandas as pd

from data_loader import load_events


def validate_events(df):
    """Prüft die Veranstaltungsdaten auf Plausibilität."""

    issues = []

    for _, event in df.iterrows():

        event_id = event["event_id"]
        title = event["title"]

        def add_issue(message):
            issues.append({
                "event_id": event_id,
                "title": title,
                "problem": message
            })

        # 1. Datum prüfen
        start = pd.to_datetime(
            event["start_date"], errors="coerce"
        )
        end = pd.to_datetime(
            event["end_date"], errors="coerce"
        )

        if pd.isna(start) or pd.isna(end):
            add_issue("Ungültiges Datum")

        elif end < start:
            add_issue("Enddatum liegt vor Startdatum")

        # 2. Altersgruppen prüfen
        min_age = event["min_age"]
        max_age = event["max_age"]

        if pd.isna(min_age) or pd.isna(max_age):
            add_issue("Altersangabe fehlt")

        elif min_age > max_age:
            add_issue("Mindestalter größer als Höchstalter")

        # 3. Teilnehmerzahl prüfen
        capacity = event["capacity"]

        if pd.isna(capacity) or capacity <= 0:
            add_issue("Ungültige Teilnehmerzahl")

        # 4. Teilnahmegebühr prüfen
        price = event["price"]

        if pd.isna(price) or price < 0:
            add_issue("Ungültige Teilnahmegebühr")

        # 5. Veranstaltungsort prüfen
        location = event["location"]

        if pd.isna(location) or not str(location).strip():
            add_issue("Veranstaltungsort fehlt")

        # 6. Uhrzeiten prüfen
        start_time = event["start_time"]
        end_time = event["end_time"]

        try:
            start_minutes = (
                    int(start_time[:2]) * 60
                    + int(start_time[3:5])
            )

            end_minutes = (
                    int(end_time[:2]) * 60
                    + int(end_time[3:5])
            )

            if (
                    start.date() == end.date()
                    and end_minutes <= start_minutes
            ):
                add_issue("Endzeit liegt vor oder auf Startzeit")

        except (ValueError, TypeError):
            add_issue("Ungültige Uhrzeit")

    return pd.DataFrame(
        issues,
        columns=["event_id", "title", "problem"]
    )


if __name__ == "__main__":

    events = load_events()
    issues = validate_events(events)

    print("=" * 60)
    print("DATENVALIDIERUNG")
    print("=" * 60)

    print(f"Geprüfte Veranstaltungen: {len(events)}")
    print(f"Gefundene Probleme: {len(issues)}")

    if issues.empty:
        print("\nKeine Probleme gefunden!")
    else:
        print("\nGefundene Probleme:")
        print(issues.to_string(index=False))
