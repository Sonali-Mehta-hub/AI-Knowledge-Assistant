import json

import pytest

from rag.generator import generate_answer


class MockLLM:
    def generate(self, prompt):
        return json.dumps(
            {
                "answer": "Employees must never share passwords.",
                "evidence_ids": ["policy-1"],
            }
        )


def test_generate_answer_success():
    query = "What is the password policy?"

    context = [
        {
            "id": "policy-1",
            "text": "Employees must never share passwords.",
            "citation": {
                "source": "it_security_policy.pdf",
                "page": 1,
                "section": "Password Guidelines",
            },
        }
    ]

    result = generate_answer(query, context, MockLLM())

    assert result.answer == "Employees must never share passwords."
    assert result.evidence_ids == ["policy-1"]


def test_generate_answer_with_missing_llm():
    with pytest.raises(ValueError):
        generate_answer("What is the policy?", [], None)


def test_generate_answer_with_empty_response():
    class EmptyLLM:
        def generate(self, prompt):
            return "   "

    context = [{"id": "sample-1", "text": "Sample context", "citation": {}}]

    with pytest.raises(RuntimeError):
        generate_answer("What is the policy?", context, EmptyLLM())


def test_generate_answer_with_llm_error():
    class FailingLLM:
        def generate(self, prompt):
            raise ConnectionError("Connection failed")

    context = [{"id": "sample-1", "text": "Sample context", "citation": {}}]

    with pytest.raises(RuntimeError):
        generate_answer("What is the policy?", context, FailingLLM())


@pytest.mark.parametrize(
    "response",
    [
        "not-json",
        '{"answer": "Answer", "evidence_ids": "policy-1"}',
        '{"answer": "", "evidence_ids": []}',
        '{"answer": "Answer", "evidence_ids": [1]}',
    ],
)
def test_generate_answer_rejects_invalid_structured_response(response):
    class InvalidLLM:
        def generate(self, prompt):
            return response

    context = [{"id": "policy-1", "text": "Sample context", "citation": {}}]

    with pytest.raises(RuntimeError):
        generate_answer("What is the policy?", context, InvalidLLM())
