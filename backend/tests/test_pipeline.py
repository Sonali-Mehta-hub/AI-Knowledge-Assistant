from ingestion.pipeline import process_document

files = [
    "../data/raw/synthetic/company_overview.md",
    "../data/raw/synthetic/employee_onboarding.docx",
    "../data/raw/synthetic/it_security_policy.pdf",
    "../data/raw/synthetic/employee_directory.csv",
]

total_records = 0

for file_path in files:

    print("\nFILE:", file_path)

    try:
        records = process_document(file_path)

        print("Total chunks generated:", len(records))

        total_records += len(records)

        for index, record in enumerate(records):
            print("\nRECORD:", index + 1)
            print("TEXT:", record["text"])
            print("METADATA:", record["metadata"])

    except Exception as error:
        print("ERROR:", error)

print("\n" + "=" * 40)
print("FINAL PROCESSING SUMMARY")
print("=" * 40)
print("Total documents:", len(files))
print("Total records processed:", total_records)
print("=" * 40)
