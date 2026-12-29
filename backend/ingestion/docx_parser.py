
from pathlib import Path
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table
from docx.oxml.text.paragraph import CT_P
from docx.oxml.table import CT_Tbl


def parse_docx(file_path):
    file_path = Path(file_path)
    document = Document(file_path)

    records = []
    current_section = "Introduction"
    current_content = []

    def save_record():
        text = "\n".join(current_content).strip()

        if text:
            records.append({
                "text": text,
                "metadata": {
                    "source": file_path.name,
                    "file_type": "docx",
                    "section": current_section,
                    "page": None
                }
            })

    for element in document.element.body.iterchildren():

        if isinstance(element, CT_P):
            paragraph = Paragraph(element, document)
            text = paragraph.text.strip()

            if not text:
                continue

            if paragraph.style.name.startswith("Heading"):
                save_record()
                current_section = text
                current_content = [text]
            else:
                current_content.append(text)

        elif isinstance(element, CT_Tbl):
            table = Table(element, document)

            for row in table.rows:
                values = [
                    cell.text.strip().replace("\n", " ")
                    for cell in row.cells
                ]

                current_content.append(" | ".join(values))

    save_record()

    return records
