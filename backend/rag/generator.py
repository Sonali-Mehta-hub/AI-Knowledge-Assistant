import json
from dataclasses import dataclass

from rag.prompt_template import build_prompt


@dataclass(frozen=True)
class GeneratedAnswer:
    answer: str
    evidence_ids: list[str]


def generate_answer(
    query: str, context: list[dict], llm_client
) -> GeneratedAnswer:
    prompt = build_prompt(query, context)

    if llm_client is None:
        raise ValueError("LLM client is not configured.")

    try:
        response = llm_client.generate(prompt)

        if not isinstance(response, str) or not response.strip():
            raise ValueError("LLM returned an empty or invalid response.")

        result = json.loads(response)
        if not isinstance(result, dict):
            raise ValueError("LLM returned an invalid answer structure.")

        answer = result.get("answer")
        evidence_ids = result.get("evidence_ids")
        if (
            not isinstance(answer, str)
            or not answer.strip()
            or not isinstance(evidence_ids, list)
            or any(not isinstance(evidence_id, str) for evidence_id in evidence_ids)
        ):
            raise ValueError("LLM returned an invalid answer structure.")

        return GeneratedAnswer(
            answer=answer.strip(),
            evidence_ids=evidence_ids,
        )

    except Exception as error:
        raise RuntimeError("Answer generation failed.") from error
