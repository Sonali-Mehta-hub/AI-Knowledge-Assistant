from embeddings.document_embedder import generate_document_embeddings

records = [
    {
        "text": "Employees must enable Multi-Factor Authentication.",
        "metadata": {
            "source": "it_security_policy.pdf",
            "file_type": "pdf",
            "section": "Account Security",
            "page": 1,
            "chunk_index": 0,
        },
    },
    {
        "text": "New employees receive their company laptop on their first day.",
        "metadata": {
            "source": "employee_onboarding.docx",
            "file_type": "docx",
            "section": "First Day",
            "page": None,
            "chunk_index": 0,
        },
    },
]

results = generate_document_embeddings(records)

print("Total embeddings:", len(results))
print("Embedding shape:", results[0]["embedding"].shape)
print("First chunk:", results[0]["text"])
print("Metadata:", results[0]["metadata"])
