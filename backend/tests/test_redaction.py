from ingestion.redaction import redact_sensitive_data


def test_email_redaction():

    text = "Contact Rahul at rahul@nexora.com"

    result = redact_sensitive_data(text)

    assert "[EMAIL REDACTED]" in result
    assert "rahul@nexora.com" not in result


def test_phone_redaction():

    text = "Contact number is 9876543210"

    result = redact_sensitive_data(text)

    assert "[PHONE REDACTED]" in result
    assert "9876543210" not in result


def test_multiple_sensitive_data():

    text = """
    Email: rahul@nexora.com
    Phone: +91 9876543210
    """

    result = redact_sensitive_data(text)

    assert "rahul@nexora.com" not in result
    assert "9876543210" not in result


def test_normal_text():

    text = "Employees must follow company security policies."

    result = redact_sensitive_data(text)

    assert result == text


def test_invalid_input():

    try:
        redact_sensitive_data(123)
    except TypeError:
        pass
    else:
        raise AssertionError("Expected TypeError")


if __name__ == "__main__":

    test_email_redaction()
    test_phone_redaction()
    test_multiple_sensitive_data()
    test_normal_text()
    test_invalid_input()

    print("All redaction tests passed!")
