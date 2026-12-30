import re

EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")

PHONE_PATTERN = re.compile(r"(?<!\w)(?:\+91[\s-]?)?[6-9]\d{9}(?!\w)")


def redact_email(text):

    return EMAIL_PATTERN.sub("[EMAIL REDACTED]", text)


def redact_phone(text):

    return PHONE_PATTERN.sub("[PHONE REDACTED]", text)


def redact_sensitive_data(text):

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    text = redact_email(text)
    text = redact_phone(text)

    return text
