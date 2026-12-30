import pytest

from rag.query_processor import is_greeting


@pytest.mark.parametrize(
    "query",
    [
        "Hi",
        "Hiii",
        "  HIII!!!  ",
        "hello?",
        "HEY!",
        "Good morning.",
        "good   afternoon",
        "GOOD EVENING!!!",
    ],
)
def test_is_greeting_accepts_simple_variations(query):
    assert is_greeting(query) is True


@pytest.mark.parametrize(
    "query",
    [
        "Hi, what is the password policy?",
        "Hey, who coordinates employee onboarding?",
        "Good morning, can you summarize the handbook?",
        "What is Google's revenue?",
        "",
    ],
)
def test_is_greeting_does_not_match_knowledge_questions(query):
    assert is_greeting(query) is False
