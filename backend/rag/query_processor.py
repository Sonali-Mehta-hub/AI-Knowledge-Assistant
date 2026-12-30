import re


_GREETING_PATTERN = re.compile(
    r"(?:hi+|hello+|hey+|good (?:morning|afternoon|evening))"
)


def process_query(query: object) -> str:
    if not isinstance(query, str):
        raise TypeError("Query must be a string.")

    processed_query = query.strip()
    if not processed_query:
        raise ValueError("Query cannot be empty.")

    return processed_query


def is_greeting(query: object) -> bool:
    if not isinstance(query, str):
        return False

    normalized_query = query.casefold().strip()
    normalized_query = re.sub(r"^[^\w]+|[^\w]+$", "", normalized_query)
    normalized_query = re.sub(r"\s+", " ", normalized_query)
    return _GREETING_PATTERN.fullmatch(normalized_query) is not None
