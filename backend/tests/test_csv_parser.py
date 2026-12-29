from ingestion.csv_parser import parse_csv

file_path = "../data/raw/synthetic/employee_directory.csv"

records = parse_csv(file_path)

print("Total records extracted:", len(records))

for record in records:
    print("\nTEXT:", record["text"])
    print("METADATA:", record["metadata"])
