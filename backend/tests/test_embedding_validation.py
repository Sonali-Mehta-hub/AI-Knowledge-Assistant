from embeddings.document_embedder import generate_document_embeddings

valid_record = {
    "text": "Employees must enable MFA.",
    "metadata": {"source": "it_security_policy.pdf", "file_type": "pdf"},
}


def check_error(name, records, batch_size=32):

    try:
        generate_document_embeddings(records, batch_size)
        print(name, "- FAILED: Error was not raised")

    except (ValueError, TypeError) as error:
        print(name, "- PASSED:", error)


check_error("Missing text", [{"metadata": {}}])

check_error("Empty text", [{"text": "   ", "metadata": {}}])

check_error("Missing metadata", [{"text": "Hello"}])

check_error("Invalid metadata", [{"text": "Hello", "metadata": []}])

check_error("Zero batch size", [valid_record], 0)

check_error("Negative batch size", [valid_record], -5)

check_error("Invalid records", "not a list")

print("Empty list:", generate_document_embeddings([]))
