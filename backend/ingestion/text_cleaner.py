import re


def clean_text(text):

    text = text.replace("\x00", "")

    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    lines = []

    for line in text.splitlines():
        if line.lstrip().startswith(("-", "*", "•")):
            indent = len(line) - len(line.lstrip())
            content = re.sub(r"[ \t]+", " ", line.lstrip())
            lines.append(" " * indent + content)
        else:
            lines.append(re.sub(r"[ \t]+", " ", line.strip()))

    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()
