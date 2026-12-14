
from pathlib import Path
from docx import Document

BASE_DIR = Path(__file__).resolve().parent.parent

TEMPLATE_PATH = (
        BASE_DIR
        / "contracts"
        / "Jahresvereinbarung_Muster_Hackathon_2026.docx"
)

document = Document(TEMPLATE_PATH)

print("ABSÄTZE MIT DATUM ODER WIESBADEN")
print("=" * 60)

for index, paragraph in enumerate(document.paragraphs):
    text = paragraph.text

    if "15.09" in text or "Wiesbaden, den" in text:
        print(f"Absatz {index}: {text!r}")

        for run_index, run in enumerate(paragraph.runs):
            print(f"  Run {run_index}: {run.text!r}")

print("\nXML-TEXTKNOTEN MIT DATUM")
print("=" * 60)

nodes = document.element.xpath(".//w:t")

for index, node in enumerate(nodes):
    text = node.text or ""

    if "15.09" in text or "2026" in text:
        print(f"Knoten {index}: {text!r}")
        print("Nachfolgende Knoten:")

        for next_node in nodes[index:index + 5]:
            print(f"  {next_node.text!r}")
