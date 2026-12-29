import pytest
import pymupdf
from docx import Document

from ingestion.chunker import (
    MAX_SEQUENCE_LENGTH,
    _SPECIAL_TOKEN_COUNT,
    chunk_records,
    count_tokens,
    tokenizer,
)
from ingestion.pipeline import process_document


@pytest.mark.parametrize(
    ("file_type", "metadata", "text"),
    [
        (
            "markdown",
            {
                "source": "guide.md",
                "file_type": "markdown",
                "section": "Security",
                "page": None,
            },
            "# Security\n\nUse strong passwords. Enable MFA.",
        ),
        (
            "docx",
            {
                "source": "guide.docx",
                "file_type": "docx",
                "section": "Access",
                "page": None,
            },
            "Access\nEmployees | Role\nAva | Admin",
        ),
        (
            "pdf",
            {
                "source": "policy.pdf",
                "file_type": "pdf",
                "section": "Access",
                "page": 4,
            },
            "Access\nEmployees must use MFA.",
        ),
        (
            "csv",
            {
                "source": "employees.csv",
                "file_type": "csv",
                "section": None,
                "page": None,
                "row": 2,
                "columns": ["name", "role"],
            },
            "name: Ava\nrole: Admin",
        ),
    ],
)
def test_preserves_format_metadata_and_content(file_type, metadata, text):
    chunks = chunk_records([{"text": text, "metadata": metadata}])

    assert len(chunks) == 1
    assert chunks[0]["text"] == text
    assert {
        key: value
        for key, value in chunks[0]["metadata"].items()
        if key not in {"chunk_index", "token_count"}
    } == metadata
    assert chunks[0]["metadata"]["chunk_index"] == 0
    assert chunks[0]["metadata"]["token_count"] == count_tokens(text)
    assert chunks[0]["metadata"]["file_type"] == file_type
    assert count_tokens(text) + _SPECIAL_TOKEN_COUNT <= MAX_SEQUENCE_LENGTH


def test_csv_rows_are_independent_records_without_cross_row_overlap():
    rows = [
        {
            "text": "name: Ava\nrole: Engineer",
            "metadata": {"source": "employees.csv", "file_type": "csv", "row": 2},
        },
        {
            "text": "name: Noah\nrole: Analyst",
            "metadata": {"source": "employees.csv", "file_type": "csv", "row": 3},
        },
    ]

    chunks = chunk_records(rows)

    assert len(chunks) == 2
    assert [chunk["metadata"]["row"] for chunk in chunks] == [2, 3]
    assert "Noah" not in chunks[0]["text"]
    assert "Ava" not in chunks[1]["text"]


def test_oversized_text_is_split_with_real_token_overlap_and_within_limit():
    text = "".join(
        f"Nexora employees follow security policy item {index} carefully. "
        for index in range(250)
    )
    chunks = chunk_records(
        [
            {
                "text": text,
                "metadata": {
                    "source": "policy.md",
                    "file_type": "markdown",
                    "section": "Security",
                },
            }
        ]
    )

    assert len(chunks) > 2
    for chunk in chunks:
        token_count = count_tokens(chunk["text"])
        assert token_count == chunk["metadata"]["token_count"]
        assert token_count <= 400
        assert token_count + _SPECIAL_TOKEN_COUNT <= MAX_SEQUENCE_LENGTH

    previous_ids = tokenizer.backend_tokenizer.encode(
        chunks[0]["text"], add_special_tokens=False
    ).ids
    next_ids = tokenizer.backend_tokenizer.encode(
        chunks[1]["text"], add_special_tokens=False
    ).ids
    shared = max(
        (
            size
            for size in range(1, min(len(previous_ids), len(next_ids)) + 1)
            if previous_ids[-size:] == next_ids[:size]
        ),
        default=0,
    )

    assert 40 <= shared <= 55
    assert all(
        any(f"item {index} " in chunk["text"] for chunk in chunks)
        for index in range(250)
    )


def test_empty_and_whitespace_records_produce_no_chunks():
    assert (
        chunk_records(
            [
                {
                    "text": "",
                    "metadata": {"source": "empty.md", "file_type": "markdown"},
                },
                {
                    "text": " \n\t ",
                    "metadata": {"source": "blank.md", "file_type": "markdown"},
                },
            ]
        )
        == []
    )


def test_repeated_pdf_page_boundaries_are_removed_but_page_metadata_is_kept():
    records = [
        {
            "text": f"NEXORA INTERNAL\nPolicy content for page {page}.\nConfidential",
            "metadata": {
                "source": "policy.pdf",
                "file_type": "pdf",
                "section": "Policy",
                "page": page,
            },
        }
        for page in range(1, 4)
    ]
    records.append(
        {
            "text": "NEXORA INTERNAL\nA separate document's content.\nConfidential",
            "metadata": {
                "source": "other.pdf",
                "file_type": "pdf",
                "section": "Introduction",
                "page": 1,
            },
        }
    )

    chunks = chunk_records(records)

    assert len(chunks) == 4
    assert all(
        "NEXORA INTERNAL" not in chunk["text"]
        for chunk in chunks
        if chunk["metadata"]["source"] == "policy.pdf"
    )
    assert all(
        "Confidential" not in chunk["text"]
        for chunk in chunks
        if chunk["metadata"]["source"] == "policy.pdf"
    )
    assert chunks[-1]["text"] == records[-1]["text"]
    assert [chunk["metadata"]["page"] for chunk in chunks] == [1, 2, 3, 1]


def test_pipeline_returns_cleaned_chunks_for_markdown(tmp_path):
    markdown_file = tmp_path / "guide.md"
    markdown_file.write_text(
        "# Security\n\nUse strong passwords.\n\n# Support\n\nContact Nexora support.",
        encoding="utf-8",
    )

    chunks = process_document(markdown_file)

    assert [chunk["metadata"]["section"] for chunk in chunks] == ["Security", "Support"]
    assert all(
        chunk["metadata"]["chunk_index"] == index for index, chunk in enumerate(chunks)
    )


def test_pipeline_chunks_markdown_docx_pdf_and_csv_files(tmp_path):
    markdown_file = tmp_path / "guide.md"
    markdown_file.write_text("# Security\n\nUse MFA.", encoding="utf-8")

    docx_file = tmp_path / "guide.docx"
    document = Document()
    document.add_heading("Access", level=1)
    document.add_paragraph("Employees use individual accounts.")
    table = document.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "Role"
    table.rows[0].cells[1].text = "Owner"
    document.save(docx_file)

    pdf_file = tmp_path / "policy.pdf"
    with pymupdf.open() as pdf:
        for page_number in range(1, 4):
            page = pdf.new_page()
            page.insert_text((72, 72), "NEXORA INTERNAL")
            page.insert_text((72, 110), f"Policy page {page_number}.")
            page.insert_text((72, 750), "Confidential")
        pdf.save(pdf_file)

    csv_file = tmp_path / "employees.csv"
    csv_file.write_text("name,role\nAva,Engineer\nNoah,Analyst\n", encoding="utf-8")

    outputs = {
        "markdown": process_document(markdown_file),
        "docx": process_document(docx_file),
        "pdf": process_document(pdf_file),
        "csv": process_document(csv_file),
    }

    assert outputs["markdown"][0]["metadata"]["section"] == "Security"
    assert "Role | Owner" in outputs["docx"][0]["text"]
    assert [chunk["metadata"]["page"] for chunk in outputs["pdf"]] == [1, 2, 3]
    assert all("NEXORA INTERNAL" not in chunk["text"] for chunk in outputs["pdf"])
    assert [chunk["metadata"]["row"] for chunk in outputs["csv"]] == [2, 3]
    assert all(
        count_tokens(chunk["text"]) + _SPECIAL_TOKEN_COUNT <= MAX_SEQUENCE_LENGTH
        for chunks in outputs.values()
        for chunk in chunks
    )
