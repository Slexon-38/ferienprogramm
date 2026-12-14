import sys

from pathlib import Path
from datetime import datetime
from decimal import Decimal

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH


def get_resource_path(relative_path):
    """
    Ermittelt den Pfad zu eingebundenen Ressourcen.
    Funktioniert in PyCharm und in einer PyInstaller-EXE.
    """
    if getattr(sys, "frozen", False):
        base_path = Path(sys._MEIPASS)
    else:
        base_path = Path(__file__).resolve().parent.parent

    return base_path / relative_path


BASE_DIR = Path(__file__).resolve().parent.parent

TEMPLATE_PATH = get_resource_path(
    Path("contracts")
    / "Jahresvereinbarung_Muster_Hackathon_2026.docx"
)

OUTPUT_DIR = BASE_DIR / "contracts" / "generated"


def format_money(value):
    amount = Decimal(str(value))
    formatted = f"{amount:,.2f}"
    return formatted.replace(",", "X").replace(".", ",").replace("X", ".")


def format_date(value):
    return datetime.strptime(value, "%Y-%m-%d").strftime("%d.%m.%Y")


def set_cell(cell, value):
    cell.text = str(value)


def format_date_range(start, end):
    start_date = datetime.strptime(start, "%Y-%m-%d")
    end_date = datetime.strptime(end, "%Y-%m-%d")

    if start_date == end_date:
        return start_date.strftime("%d.%m.%Y")

    if (
            start_date.month == end_date.month
            and start_date.year == end_date.year
    ):
        return (
            f"{start_date.day:02d}.–"
            f"{end_date.strftime('%d.%m.%Y')}"
        )

    return (
        f"{start_date.strftime('%d.%m.%Y')}–"
        f"{end_date.strftime('%d.%m.%Y')}"
    )


def set_location_paragraph(document, location_text):
    """
    Trägt den Veranstaltungsort direkt hinter
    der Beschriftung 'Veranstaltungsort:' ein.
    """

    for paragraph in document.paragraphs:

        if paragraph.text.strip().startswith("Veranstaltungsort:"):

            # Beschriftung erhalten
            if paragraph.runs:
                paragraph.runs[0].text = "Veranstaltungsort: "

                # Übrige Runs entfernen
                for run in paragraph.runs[1:]:
                    run.text = ""

                # Neuen Text hinzufügen
                paragraph.add_run(location_text)

            else:
                paragraph.text = (
                    f"Veranstaltungsort: {location_text}"
                )

            return True

    return False


def remove_old_location_text(document):
    """
    Entfernt die alte Ortsangabe aus Word-Textfeldern.
    Andere Texte bleiben unverändert.
    """

    old_text = "Nach Absprache zwischen VP1 und VP2"

    # Alle Textknoten im Word-Dokument untersuchen
    text_nodes = document.element.xpath(".//w:t")

    removed = 0

    for node in text_nodes:
        if node.text and old_text in node.text:
            node.text = node.text.replace(old_text, "")
            removed += 1

    return removed


def replace_text_in_xml(document, old_text, new_text):
    """
    Ersetzt einen vollständigen Text innerhalb eines
    einzelnen XML-Textknotens der Word-Datei.
    """
    count = 0

    for node in document.element.xpath(".//w:t"):
        if node.text and old_text in node.text:
            node.text = node.text.replace(
                old_text, new_text
            )
            count += 1

    return count


def reset_signature_date(document):
    """
    Entfernt ausschließlich das feste Unterschriftsdatum
    auf der linken Seite des Unterschriftenbereichs.
    """

    for paragraph in document.paragraphs:
        if (
                "Wiesbaden, den 15.09.2026"
                not in paragraph.text
        ):
            continue

        runs = paragraph.runs

        # Prüfen, ob die erwartete Vorlagenstruktur vorliegt
        if (
                len(runs) > 6
                and "".join(
            run.text for run in runs[3:7]
        ) == "15.09.2026"
        ):
            runs[3].text = "______________"

            for run in runs[4:7]:
                run.text = ""

            return True

    return False


def generate_word_contract(contract, filename=None, output_path=None):
    if not contract.events:
        raise ValueError("Der Vertrag enthält keine Veranstaltungen.")

    document = Document(TEMPLATE_PATH)

    # TABELLE 0: Vertragspartner
    partner_table = document.tables[0]

    set_cell(partner_table.cell(2, 1), contract.partner.name)
    set_cell(partner_table.cell(3, 1), contract.partner.address)
    set_cell(partner_table.cell(4, 1), contract.partner.phone)
    set_cell(partner_table.cell(5, 1), contract.partner.email)
    set_cell(partner_table.cell(7, 1), contract.partner.tax_id)

    if contract.partner.sap_number:
        set_cell(partner_table.cell(8, 1), contract.partner.sap_number)

    # TABELLE 2: Veranstaltungen
    event_table = document.tables[2]

    # Beispielzeilen entfernen, Kopfzeile behalten
    for row in list(event_table.rows)[1:]:
        event_table._tbl.remove(row._tr)

    for event in contract.events:
        row = event_table.add_row()

        values = [
            event.title,
            format_date_range(
                event.start_date,
                event.end_date,
            ),
            f"{event.start_time}–{event.end_time}",
            "Zu prüfen",
            f"{event.capacity if event.capacity is not None else '–'} TN\n"
            f"{event.min_age if event.min_age is not None else '–'}–"
            f"{event.max_age if event.max_age is not None else '–'} Jahre",
            f"{format_money(event.contract_amount)} €",
        ]

        for index, value in enumerate(values):
            set_cell(row.cells[index], value)

    # TABELLE 3: Gesamtbetrag
    total_table = document.tables[3]

    set_cell(
        total_table.cell(0, 0),
        f"BETRAG: {format_money(contract.costs.total)} €"
    )

    # TABELLE 4: Kostenübersicht
    costs_table = document.tables[4]

    # Vorhandene Beispielbeträge zurücksetzen
    for row in costs_table.rows[1:]:
        for cell in row.cells[1:]:
            set_cell(cell, "–")

    # Für die Herbst-Beispieldaten die Herbst-Zeile füllen
    autumn_row = costs_table.rows[3]

    amounts = [
        contract.costs.honorarium,
        contract.costs.material,
        contract.costs.room_rental,
        contract.costs.other,
        contract.costs.total,
    ]

    for index, amount in enumerate(amounts, start=1):
        set_cell(
            autumn_row.cells[index],
            f"{format_money(amount)} €"
        )

    # Veranstaltungsorte sammeln
    locations = list(dict.fromkeys(
        event.location.strip()
        for event in contract.events
        if event.location and event.location.strip()
    ))

    if len(locations) == 1:
        location_text = locations[0]
    elif locations:
        location_text = "; ".join(locations)
    else:
        location_text = "Noch zu prüfen"

    success = set_location_paragraph(
        document,
        location_text
    )

    removed = remove_old_location_text(document)

    if removed:
        print(
            f"Alte Ortsangabe entfernt "
            f"({removed} Textstelle(n))."
        )
    else:
        print(
            "HINWEIS: Alte Ortsangabe wurde "
            "nicht als einzelner Textknoten gefunden."
        )

    if success:
        print("Veranstaltungsort erfolgreich eingetragen.")
    else:
        print("WARNUNG: Veranstaltungsort nicht gefunden.")


    # Nicht verifizierte Standardangaben der Vorlage
    # durch neutrale Prüfhinweise ersetzen.

    replacements = {
        "Kein Mittagessen": "Angaben prüfen",
        "VP2 stellt zusätzlich Betreuungspersonal zur Verfügung.":
            "Angaben prüfen",
    }

    for old_text, new_text in replacements.items():
        count = replace_text_in_xml(
            document,
            old_text,
            new_text
        )

        print(
            f"Vorlagenangabe ersetzt: "
            f"{old_text[:35]}... ({count} Fundstellen)"
        )

    success = reset_signature_date(document)

    if success:
        print("Unterschriftsdatum erfolgreich zurückgesetzt.")
    else:
        print("WARNUNG: Unterschriftsdatum nicht zurückgesetzt.")

    # Speicherort bestimmen
    if output_path is not None:
        target_path = Path(output_path)
    else:
        if filename is None:
            filename = f"Vertragsentwurf_{contract.year}.docx"

        target_path = OUTPUT_DIR / filename

    # Zielordner erstellen, falls erforderlich
    target_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Word-Dokument direkt speichern
    document.save(target_path)

    return target_path



