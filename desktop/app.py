
import customtkinter as ctk

from tkinter import filedialog, messagebox
from pathlib import Path

from core.data_loader import load_events
from contracts.contract_model import ContractPartner
from contracts.contract_service import create_contract
from contracts.word_generator import generate_word_contract
from export.open_data_package import create_open_data_package

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")



def format_euro(value):
    formatted = f"{value:,.2f}"
    return (
            formatted.replace(",", "X")
            .replace(".", ",")
            .replace("X", ".")
            + " €"
    )


class ContractGeneratorApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Ferienprogramm – Vertragsgenerator")
        self.geometry("1100x750")
        self.minsize(900, 600)

        self.excel_path = None
        self.events_df = None
        self.selected_event_ids = set()

        self.search_var = ctk.StringVar()
        self.search_var.trace_add(
            "write",
            self.on_search_changed
        )

        self.build_ui()

    def build_ui(self):
        # Überschrift
        self.header = ctk.CTkLabel(
            self,
            text="Ferienprogramm – Vertragsgenerator",
            font=ctk.CTkFont(size=26, weight="bold")
        )
        self.header.pack(
            padx=30,
            pady=(25, 20),
            anchor="w"
        )

        # Hauptnavigation
        self.tabs = ctk.CTkTabview(self)
        self.tabs.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(0, 25)
        )

        self.tab_events = self.tabs.add("1. Veranstaltungen")
        self.tab_partner = self.tabs.add("2. Vertragspartner")
        self.tab_contract = self.tabs.add("3. Vertrag erstellen")
        self.tab_open_data = self.tabs.add("4. Open Data")

        self.build_events_tab()
        self.build_partner_tab()
        self.build_contract_tab()
        self.build_open_data_tab()

    # --------------------------------------------------
    # TAB 1: VERANSTALTUNGEN
    # --------------------------------------------------

    def build_events_tab(self):
        self.file_frame = ctk.CTkFrame(self.tab_events)
        self.file_frame.pack(
            fill="x",
            padx=15,
            pady=(15, 10)
        )

        ctk.CTkLabel(
            self.file_frame,
            text="Excel-Datei auswählen",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(
            padx=15,
            pady=(15, 5),
            anchor="w"
        )

        ctk.CTkButton(
            self.file_frame,
            text="Excel-Datei öffnen",
            command=self.select_excel_file
        ).pack(
            padx=15,
            pady=10,
            anchor="w"
        )

        self.file_path_label = ctk.CTkLabel(
            self.file_frame,
            text="Noch keine Datei ausgewählt",
            text_color="gray",
            wraplength=850
        )
        self.file_path_label.pack(
            padx=15,
            pady=(0, 15),
            anchor="w"
        )

        self.status_label = ctk.CTkLabel(
            self.tab_events,
            text="Bitte eine Excel-Datei auswählen."
        )
        self.status_label.pack(
            padx=15,
            pady=(5, 10),
            anchor="w"
        )

        self.search_entry = ctk.CTkEntry(
            self.tab_events,
            placeholder_text="Veranstaltung oder ID suchen ...",
            textvariable=self.search_var,
            height=38
        )
        self.search_entry.pack(
            fill="x",
            padx=15,
            pady=(0, 10)
        )

        self.selection_frame = ctk.CTkFrame(
            self.tab_events,
            fg_color="transparent"
        )
        self.selection_frame.pack(
            fill="x",
            padx=15,
            pady=(0, 10)
        )

        self.selection_label = ctk.CTkLabel(
            self.selection_frame,
            text="0 Veranstaltungen ausgewählt",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.selection_label.pack(side="left")

        ctk.CTkButton(
            self.selection_frame,
            text="Auswahl aufheben",
            command=self.clear_selection,
            width=140
        ).pack(side="right")

        self.events_frame = ctk.CTkScrollableFrame(
            self.tab_events,
            label_text="Veranstaltungen"
        )
        self.events_frame.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 15)
        )

    # --------------------------------------------------
    # TAB 2: VERTRAGSPARTNER
    # --------------------------------------------------

    def build_partner_tab(self):
        self.partner_frame = ctk.CTkScrollableFrame(
            self.tab_partner,
            label_text="Vertragspartnerdaten"
        )
        self.partner_frame.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        self.partner_entries = {}

        fields = [
            ("name", "Name / Organisation *"),
            ("address", "Adresse"),
            ("phone", "Telefon"),
            ("email", "E-Mail"),
            ("tax_id", "Steuernummer"),
            ("sap_number", "SAP-Nummer"),
        ]

        for field_key, field_label in fields:
            ctk.CTkLabel(
                self.partner_frame,
                text=field_label
            ).pack(
                padx=20,
                pady=(12, 3),
                anchor="w"
            )

            entry = ctk.CTkEntry(
                self.partner_frame,
                placeholder_text=field_label,
                height=38
            )
            entry.pack(
                fill="x",
                padx=20,
                pady=(0, 5)
            )

            self.partner_entries[field_key] = entry

        ctk.CTkButton(
            self.partner_frame,
            text="Vertragspartner prüfen",
            command=self.test_partner
        ).pack(
            padx=20,
            pady=20,
            anchor="w"
        )

    # --------------------------------------------------
    # TAB 3: VERTRAG ERSTELLEN
    # --------------------------------------------------

    def build_contract_tab(self):
        self.contract_frame = ctk.CTkFrame(
            self.tab_contract
        )
        self.contract_frame.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        ctk.CTkLabel(
            self.contract_frame,
            text="Vertragsübersicht",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(
            padx=20,
            pady=(25, 15),
            anchor="w"
        )

        self.contract_summary = ctk.CTkTextbox(
            self.contract_frame,
            font=ctk.CTkFont(size=14),
            wrap="word",
            height=300
        )

        self.contract_summary.insert(
            "1.0",
            "Noch keine Veranstaltungen ausgewählt."
        )

        self.contract_summary.configure(state="disabled")

        self.contract_summary.pack(
            fill="x",
            expand=True,
            padx=20,
            pady=(0, 20)
        )

        ctk.CTkButton(
            self.contract_frame,
            text="Übersicht aktualisieren",
            command=self.update_contract_summary
        ).pack(
            padx=20,
            pady=(0, 15),
            anchor="w"
        )

        self.generate_button = ctk.CTkButton(
            self.contract_frame,
            text="Word-Vertrag erstellen",
            command=self.generate_contract,
            height=45,
            font=ctk.CTkFont(size=16, weight="bold"),
            state="disabled"
        )

        self.generate_button.pack(
            fill="x",
            padx=20,
            pady=(10, 20)
        )

    # --------------------------------------------------
    # EXCEL-DATEI
    # --------------------------------------------------

    def select_excel_file(self):
        file_path = filedialog.askopenfilename(
            title="Excel-Datei auswählen",
            filetypes=[
                ("Excel-Dateien", "*.xlsx *.xlsm")
            ]
        )

        if not file_path:
            return

        try:
            events = load_events(file_path=file_path)

            self.excel_path = Path(file_path)
            self.events_df = events

            self.selected_event_ids.clear()
            self.search_var.set("")

            self.file_path_label.configure(
                text=str(self.excel_path)
            )

            self.status_label.configure(
                text=f"{len(events)} Veranstaltungen geladen."
            )

            self.open_data_status.configure(
                text=(
                    f"Excel-Datei geladen.\n"
                    f"{len(events)} Veranstaltungen verfügbar.\n\n"
                    "Das Open-Data-Paket kann jetzt erstellt werden."
                )
            )

            self.update_selection_label()
            self.show_events()
            self.update_contract_summary()

        except Exception as error:
            messagebox.showerror(
                "Fehler beim Einlesen",
                str(error)
            )

    # --------------------------------------------------
    # VERANSTALTUNGSAUSWAHL
    # --------------------------------------------------

    def show_events(self):
        for widget in self.events_frame.winfo_children():
            widget.destroy()

        if self.events_df is None:
            return

        search_text = self.search_var.get().strip().lower()

        for _, event in self.events_df.iterrows():
            event_id = str(event["event_id"])
            title = str(event["title"])
            start_date = str(event["start_date"])
            end_date = str(event["end_date"])

            searchable_text = f"{event_id} {title}".lower()

            if search_text not in searchable_text:
                continue

            checkbox = ctk.CTkCheckBox(
                self.events_frame,
                text=(
                    f"{event_id}  |  "
                    f"{title}  |  "
                    f"{start_date} – {end_date}"
                ),
                command=lambda eid=event_id:
                self.toggle_event(eid)
            )

            if event_id in self.selected_event_ids:
                checkbox.select()
            else:
                checkbox.deselect()

            checkbox.pack(
                fill="x",
                padx=10,
                pady=8,
                anchor="w"
            )

    def toggle_event(self, event_id):
        if event_id in self.selected_event_ids:
            self.selected_event_ids.remove(event_id)
        else:
            self.selected_event_ids.add(event_id)

        self.update_selection_label()
        self.update_contract_summary()

    def update_selection_label(self):
        count = len(self.selected_event_ids)

        self.selection_label.configure(
            text=f"{count} Veranstaltungen ausgewählt"
        )

    def clear_selection(self):
        self.selected_event_ids.clear()
        self.update_selection_label()
        self.show_events()
        self.update_contract_summary()

    def on_search_changed(self, *args):
        if self.events_df is not None:
            self.show_events()

    # --------------------------------------------------
    # VERTRAGSPARTNER
    # --------------------------------------------------

    def get_contract_partner(self):
        values = {
            key: entry.get().strip()
            for key, entry in self.partner_entries.items()
        }

        if not values["name"]:
            raise ValueError(
                "Bitte einen Namen für den Vertragspartner eingeben."
            )

        return ContractPartner(
            name=values["name"],
            address=values["address"],
            phone=values["phone"],
            email=values["email"],
            tax_id=values["tax_id"],
            sap_number=values["sap_number"]
        )

    def test_partner(self):
        try:
            partner = self.get_contract_partner()

            messagebox.showinfo(
                "Vertragspartner",
                f"Name: {partner.name}\n"
                f"Adresse: {partner.address}\n"
                f"Telefon: {partner.phone}\n"
                f"E-Mail: {partner.email}\n"
                f"Steuernummer: {partner.tax_id}\n"
                f"SAP-Nummer: {partner.sap_number}"
            )

        except ValueError as error:
            messagebox.showwarning(
                "Eingabe prüfen",
                str(error)
            )

    # --------------------------------------------------
    # VERTRAGSÜBERSICHT
    # --------------------------------------------------

    def update_contract_summary(self):
        self.generate_button.configure(state="disabled")
        if self.events_df is None or not self.selected_event_ids:
            self.set_contract_summary_text(
                "Noch keine Veranstaltungen ausgewählt."
            )
            return

        selected_ids = [
            event_id
            for event_id in self.events_df["event_id"]
            if event_id in self.selected_event_ids
        ]

        lines = [
            f"Ausgewählte Veranstaltungen: {len(selected_ids)}",
            ""
        ]

        try:
            # Partnerangaben können noch unvollständig sein.
            # Für die Kostenprüfung genügt ein Platzhalter.
            partner = ContractPartner(name="Kostenprüfung")

            contract = create_contract(
                event_ids=selected_ids,
                partner=partner,
                file_path=self.excel_path
            )

            self.generate_button.configure(state="normal")

            for event in contract.events:
                lines.append(
                    f"{event.event_id} – {event.title}\n"
                    f"    {format_euro(event.contract_amount)}"
                )

            lines.extend([
                "",
                "KOSTENAUFSTELLUNG",
                "----------------------------------------",
                f"Honorar:      {format_euro(contract.costs.honorarium)}",
                f"Material:     {format_euro(contract.costs.material)}",
                f"Raummiete:    {format_euro(contract.costs.room_rental)}",
                f"Sonstiges:    {format_euro(contract.costs.other)}",
                "----------------------------------------",
                f"GESAMT:       {format_euro(contract.costs.total)}",
                "",
                "Kostenprüfung erfolgreich."
            ])

        except Exception as error:
            lines.extend([
                "KOSTENPRÜFUNG FEHLGESCHLAGEN",
                str(error),
                "",
                "Bitte Excel-Daten kontrollieren."
            ])

        self.set_contract_summary_text("\n".join(lines))

    # --------------------------------------------------
    # WORD-VERTRAG
    # --------------------------------------------------

    def generate_contract(self):
        try:
            if self.excel_path is None:
                raise ValueError(
                    "Bitte zuerst eine Excel-Datei auswählen."
                )

            if not self.selected_event_ids:
                raise ValueError(
                    "Bitte mindestens eine Veranstaltung auswählen."
                )

            partner = self.get_contract_partner()

            selected_ids = [
                event_id
                for event_id in self.events_df["event_id"]
                if event_id in self.selected_event_ids
            ]

            contract = create_contract(
                event_ids=selected_ids,
                partner=partner,
                file_path=self.excel_path
            )

            save_path = filedialog.asksaveasfilename(
                title="Word-Vertrag speichern",
                defaultextension=".docx",
                initialfile=f"Vertragsentwurf_{contract.year}.docx",
                filetypes=[
                    ("Word-Dokumente", "*.docx")
                ]
            )

            if not save_path:
                return

            destination = generate_word_contract(
                contract,
                output_path=save_path
            )

            messagebox.showinfo(
                "Vertrag erstellt",
                f"Der Word-Vertrag wurde erstellt.\n\n"
                f"Veranstaltungen: {len(contract.events)}\n"
                f"Gesamtbetrag: {contract.costs.total:.2f} €\n\n"
                f"Speicherort:\n{destination}"
            )

        except Exception as error:
            messagebox.showerror(
                "Vertrag konnte nicht erstellt werden",
                str(error)
            )

    def build_open_data_tab(self):
        frame = ctk.CTkFrame(self.tab_open_data)
        frame.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        ctk.CTkLabel(
            frame,
            text="Open-Data-Export",
            font=ctk.CTkFont(
                size=22,
                weight="bold"
            )
        ).pack(
            padx=20,
            pady=(25, 10),
            anchor="w"
        )

        description = (
            "Erstellt ein Open-Data-Paket mit:\n\n"
            "• veranstaltungen.csv\n"
            "• metadata.json\n"
            "• quality_report.json\n\n"
            "Die Daten werden vor dem Export "
            "automatisch geprüft.\n\n"
            "Hinweis: Das Paket ist ein Entwurf "
            "und noch nicht zur Veröffentlichung freigegeben."
        )

        ctk.CTkLabel(
            frame,
            text=description,
            justify="left",
            anchor="w",
            wraplength=750
        ).pack(
            fill="x",
            padx=20,
            pady=(5, 25)
        )

        self.open_data_button = ctk.CTkButton(
            frame,
            text="Open-Data-Paket exportieren",
            command=self.export_open_data,
            height=45,
            font=ctk.CTkFont(
                size=16,
                weight="bold"
            )
        )

        self.open_data_button.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )

        self.open_data_status = ctk.CTkLabel(
            frame,
            text="Bitte zuerst eine Excel-Datei laden.",
            justify="left",
            anchor="w",
            wraplength=750
        )

        self.open_data_status.pack(
            fill="x",
            padx=20,
            pady=(5, 20)
        )

    def export_open_data(self):
        try:
            if self.excel_path is None:
                raise ValueError(
                    "Bitte zuerst eine Excel-Datei auswählen."
                )

            output_dir = filedialog.askdirectory(
                title="Speicherordner für Open Data auswählen"
            )

            if not output_dir:
                return

            # Eigenen Unterordner für das Paket erstellen
            package_dir = (
                    Path(output_dir)
                    / "ferienprogramm_open_data"
            )

            # Bestehende Dateien nicht versehentlich überschreiben
            expected_files = [
                "veranstaltungen.csv",
                "metadata.json",
                "quality_report.json"
            ]

            if any(
                    (package_dir / name).exists()
                    for name in expected_files
            ):
                raise ValueError(
                    "Im Zielordner existiert bereits ein "
                    "Open-Data-Paket.\n\n"
                    "Bitte einen anderen Speicherordner wählen."
                )

            result = create_open_data_package(
                excel_path=self.excel_path,
                output_dir=package_dir
            )

            status_text = (
                "Export erfolgreich!\n\n"
                f"Veranstaltungen: {result['record_count']}\n"
                f"Speicherort: {package_dir}"
            )

            self.open_data_status.configure(
                text=status_text
            )

            messagebox.showinfo(
                "Open-Data-Export erfolgreich",
                status_text
                + "\n\nDas Paket ist noch nicht "
                  "zur Veröffentlichung freigegeben."
            )

        except Exception as error:
            self.open_data_status.configure(
                text="Export fehlgeschlagen."
            )

            messagebox.showerror(
                "Open-Data-Export fehlgeschlagen",
                str(error)
            )

    def set_contract_summary_text(self, text):
        self.contract_summary.configure(state="normal")
        self.contract_summary.delete("1.0", "end")
        self.contract_summary.insert("1.0", text)
        self.contract_summary.configure(state="disabled")



if __name__ == "__main__":
    app = ContractGeneratorApp()
    app.mainloop()
