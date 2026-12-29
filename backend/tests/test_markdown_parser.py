from ingestion.markdown_parser import parse_markdown

file_path = "../data/raw/synthetic/company_overview.md"

records = parse_markdown(file_path)

for record in records:
    print("\nSECTION:", record["metadata"]["section"])
    print("TEXT:", record["text"])
    print("METADATA:", record["metadata"])
