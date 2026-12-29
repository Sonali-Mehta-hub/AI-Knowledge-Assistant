
from pathlib import Path
from collections import Counter
import pymupdf
import re


def parse_pdf(file_path):
    file_path = Path(file_path)

    records = []
    current_section = "Introduction"
    pages = []

    with pymupdf.open(file_path) as document:

        for page in document:
            text = page.get_text("text").strip()
            lines = [line.strip() for line in text.splitlines() if line.strip()]
            pages.append(lines)

    if not pages:
        return records

    # Find repeated lines near page boundaries
    boundary_lines = []

    for lines in pages:
        boundary_lines.extend(lines[:3])
        boundary_lines.extend(lines[-3:])

    line_counts = Counter(boundary_lines)

    repeated_headers = set()

    for line, count in line_counts.items():
        if count < 2:
            continue

        appears_at_boundary = sum(
            line in (page_lines[:3] + page_lines[-3:])
            for page_lines in pages
        )

        if appears_at_boundary >= 2:
            repeated_headers.add(line)

    # Process each page
    for page_number, lines in enumerate(pages, start=1):

        current_content = []

        def save_record():
            content = "\n".join(current_content).strip()

            if content:
                records.append({
                    "text": content,
                    "metadata": {
                        "source": file_path.name,
                        "file_type": "pdf",
                        "section": current_section,
                        "page": page_number,
                    },
                })

        for line in lines:

            # Remove repeated headers and footers
            if line in repeated_headers:
                continue

            # Remove standalone page labels
            if re.fullmatch(r"Page\s+\d+", line, re.IGNORECASE):
                continue

            # Detect numbered section headings
            if re.match(r"^\d+\.\s+[A-Z]", line):
                save_record()

                current_section = re.sub(r"^\d+\.\s*", "", line)
                current_content = [line]

            else:
                current_content.append(line)

        save_record()

    return records
