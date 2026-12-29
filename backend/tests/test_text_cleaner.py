from ingestion.parser import parse_document
from ingestion.text_cleaner import clean_text

files = [
    "../data/raw/synthetic/company_overview.md",
    "../data/raw/synthetic/employee_onboarding.docx",
    "../data/raw/synthetic/it_security_policy.pdf",
    "../data/raw/synthetic/employee_directory.csv"
]

for file_path in files:

    records = parse_document(file_path)

    print("\nFILE:", file_path)

    for index, record in enumerate(records):

        original_text = record["text"]
        cleaned_text = clean_text(original_text)

        print("\nRECORD:", index + 1)
        print("BEFORE:", repr(original_text))
        print("AFTER:", repr(cleaned_text))
        print("METADATA:", record["metadata"])