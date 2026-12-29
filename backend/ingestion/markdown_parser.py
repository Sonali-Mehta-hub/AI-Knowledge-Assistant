from pathlib import Path


def parse_markdown(file_path):
    file_path = Path(file_path)

    content = file_path.read_text(encoding="utf-8")

    records = []
    current_section = "Introduction"
    current_content = []

    for line in content.splitlines():

        if line.startswith("#"):
            if current_content:
                records.append(
                    {
                        "text": "\n".join(current_content).strip(),
                        "metadata": {
                            "source": file_path.name,
                            "file_type": "markdown",
                            "section": current_section,
                            "page": None,
                        },
                    }
                )

            current_section = line.lstrip("#").strip()
            current_content = [line]

        else:
            current_content.append(line)

    if current_content:
        records.append(
            {
                "text": "\n".join(current_content).strip(),
                "metadata": {
                    "source": file_path.name,
                    "file_type": "markdown",
                    "section": current_section,
                    "page": None,
                },
            }
        )

    return records
