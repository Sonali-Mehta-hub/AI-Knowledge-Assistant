from ingestion.pdf_parser import parse_pdf

file_path = "../data/raw/synthetic/it_security_policy.pdf"

records = parse_pdf(file_path)

print("Total pages extracted:", len(records))

for record in records:
    print("\nSECTION:", record["metadata"]["section"])
    print("PAGE:", record["metadata"]["page"])
    print("TEXT:", record["text"])
    print("METADATA:", record["metadata"])
