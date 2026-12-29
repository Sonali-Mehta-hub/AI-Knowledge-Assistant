import re
from collections import Counter, defaultdict
from math import ceil

from transformers import AutoTokenizer

MODEL_NAME = "BAAI/bge-small-en-v1.5"
CHUNK_SIZE = 400
CHUNK_OVERLAP = 50
MAX_SEQUENCE_LENGTH = 512

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, use_fast=True)
_SPECIAL_TOKEN_COUNT = tokenizer.num_special_tokens_to_add(pair=False)
_CONTENT_LIMIT = min(CHUNK_SIZE, MAX_SEQUENCE_LENGTH - _SPECIAL_TOKEN_COUNT)


def _encode(text):
    return tokenizer.backend_tokenizer.encode(text, add_special_tokens=False)


def count_tokens(text):
    return len(_encode(text).ids)


def _split_oversized_unit(text):
    encoding = _encode(text)
    if len(encoding.ids) <= _CONTENT_LIMIT:
        return [text]

    units = []
    start = 0

    while start < len(encoding.ids):
        end = min(start + _CONTENT_LIMIT, len(encoding.ids))
        part = text[encoding.offsets[start][0] : encoding.offsets[end - 1][1]]
        while end > start and count_tokens(part) > _CONTENT_LIMIT:
            end -= 1
            part = text[encoding.offsets[start][0] : encoding.offsets[end - 1][1]]
        if end == start:
            raise ValueError("Tokenizer could not produce a chunk within the token limit")

        units.append(part)
        if end == len(encoding.ids):
            break
        start = max(start + 1, end - CHUNK_OVERLAP)

    return units


def _meaningful_units(text):
    units = []

    content = text.strip()
    blocks = re.split(r"(\n\s*\n)", content)
    separator = ""

    for block in blocks:
        if not block:
            continue
        if block.isspace():
            separator = block
            continue

        lines = [line for line in block.splitlines() if line.strip()]
        is_table_or_faq = any(
            "|" in line
            or re.match(r"^(?:Q(?:uestion)?|A(?:nswer)?):", line.strip(), re.I)
            for line in lines
        )

        if is_table_or_faq and len(lines) > 1:
            candidates = [
                (line, separator if index == 0 else "\n")
                for index, line in enumerate(lines)
            ]
        else:
            candidates = []
            start = 0
            preceding_separator = separator
            for match in re.finditer(r"(?<=[.!?])(\s+)", block):
                candidates.append((block[start : match.start()], preceding_separator))
                preceding_separator = match.group(1)
                start = match.end()
            candidates.append((block[start:], preceding_separator))
            if not candidates[-1][0]:
                candidates.pop()

        for candidate, within_block_separator in candidates:
            candidate = candidate.strip()
            if candidate:
                split_units = _split_oversized_unit(candidate)
                for index, unit in enumerate(split_units):
                    unit_separator = within_block_separator if index == 0 else ""
                    units.append((unit, unit_separator))
        separator = ""

    return units


def _join_units(units):
    if not units:
        return ""
    return units[0][0] + "".join(separator + text for text, separator in units[1:])


def _chunk_text(text):
    if not text or not text.strip():
        return []

    chunks = []
    current_units = []

    for unit, separator in _meaningful_units(text):
        candidate = _join_units(current_units + [(unit, separator)])

        if current_units and count_tokens(candidate) > _CONTENT_LIMIT:
            previous = _join_units(current_units)
            chunks.append(previous)

            previous_encoding = _encode(previous)
            overlap_start = max(0, len(previous_encoding.ids) - CHUNK_OVERLAP)
            overlap_text = previous[previous_encoding.offsets[overlap_start][0] :]
            with_overlap = overlap_text + separator + unit

            if count_tokens(with_overlap) <= _CONTENT_LIMIT:
                current_units = [(overlap_text, ""), (unit, separator)]
            else:
                current_units = [(unit, separator)]
        else:
            current_units.append((unit, separator))

    if current_units:
        chunks.append(_join_units(current_units))

    return chunks


def chunk_text(text):
    return _chunk_text(text)


def _remove_repeated_pdf_boundaries(records):
    pages_by_source = defaultdict(lambda: defaultdict(list))

    for record in records:
        metadata = record.get("metadata", {})
        if metadata.get("file_type") == "pdf" and metadata.get("page") is not None:
            pages_by_source[metadata.get("source")][metadata["page"]].append(record)

    page_boundaries = {}
    repeated_boundaries = {}

    for source, source_pages in pages_by_source.items():
        if len(source_pages) < 3:
            continue

        headers = Counter()
        footers = Counter()
        page_count = 0
        for page_number, page_items in source_pages.items():
            lines = [
                line.strip()
                for item in page_items
                for line in item.get("text", "").splitlines()
                if line.strip()
            ]
            if not lines:
                continue
            page_boundaries[(source, page_number)] = (lines[0], lines[-1])
            headers[lines[0]] += 1
            footers[lines[-1]] += 1
            page_count += 1

        if page_count < 3:
            continue
        threshold = max(3, ceil(page_count * 0.6))
        repeated_headers = {
            line for line, count in headers.items() if count >= threshold
        }
        repeated_footers = {
            line for line, count in footers.items() if count >= threshold
        }
        repeated_boundaries[source] = (repeated_headers, repeated_footers)

    if not page_boundaries:
        return records

    cleaned_records = []
    for record in records:
        metadata = record.get("metadata", {})
        page_key = (metadata.get("source"), metadata.get("page"))
        boundaries = page_boundaries.get(page_key)
        if metadata.get("file_type") != "pdf" or not boundaries:
            cleaned_records.append(record)
            continue

        repeated_headers, repeated_footers = repeated_boundaries.get(
            metadata.get("source"), (set(), set())
        )
        lines = record.get("text", "").splitlines()
        filtered = []
        for line in lines:
            normalized = line.strip()
            is_page_header = normalized == boundaries[0] and normalized in repeated_headers
            is_page_footer = normalized == boundaries[1] and normalized in repeated_footers
            if not (is_page_header or is_page_footer):
                filtered.append(line)

        cleaned_records.append({**record, "text": "\n".join(filtered)})

    return cleaned_records


def chunk_records(records):
    records = _remove_repeated_pdf_boundaries(records)
    chunked_records = []

    for record in records:
        metadata = record.get("metadata", {})
        text = record.get("text", "")

        for chunk in _chunk_text(text):
            token_count = count_tokens(chunk)
            if token_count + _SPECIAL_TOKEN_COUNT > MAX_SEQUENCE_LENGTH:
                raise ValueError("Chunk exceeds the embedding model's maximum sequence length")

            chunked_records.append(
                {
                    "text": chunk,
                    "metadata": {
                        **metadata,
                        "chunk_index": len(chunked_records),
                        "token_count": token_count,
                    },
                }
            )

    return chunked_records
