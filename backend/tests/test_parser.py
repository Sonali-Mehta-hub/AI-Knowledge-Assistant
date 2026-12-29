from ingestion.parser import parse_document

files = [
    "../data/raw/synthetic/company_overview.md",
    "../data/raw/synthetic/employee_onboarding.docx",
    "../data/raw/synthetic/it_security_policy.pdf",
    "../data/raw/synthetic/employee_directory.csv",
]

for file_path in files:

    records = parse_document(file_path)

    print("\nFILE:", file_path)
    print("TOTAL RECORDS:", len(records))

    for record in records:
        print("METADATA:", record["metadata"])
