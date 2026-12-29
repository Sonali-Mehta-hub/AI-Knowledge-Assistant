from ingestion.parser import parse_document

test_files = [
    "../data/raw/synthetic/company_overview.md",
    "../data/raw/synthetic/unknown.txt",
    "../data/raw/synthetic/missing.pdf",
]

for file_path in test_files:

    print("\nTesting:", file_path)

    try:
        records = parse_document(file_path)
        print("SUCCESS:", len(records), "records extracted")

    except (FileNotFoundError, ValueError, RuntimeError) as error:
        print("ERROR:", error)
