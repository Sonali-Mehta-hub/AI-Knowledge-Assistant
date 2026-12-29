from ingestion.docx_parser import parse_docx

file_path = "../data/raw/synthetic/employee_onboarding.docx"

records = parse_docx(file_path)

print("Total sections:", len(records))

for record in records:
    print("\nSECTION:", record["metadata"]["section"])
    print("TEXT:", record["text"])
    print("METADATA:", record["metadata"])
