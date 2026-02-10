import os
from typing import Dict


PROVIDER = os.getenv("LLM_PROVIDER", "mock")


def parse_with_llm(
    *,
    input_text: str,
    severity: int,
    duration_hours: int | None,
    measurements: Dict,
) -> Dict:
    
    print(f"Using LLM provider: {PROVIDER}")

    if PROVIDER == "openai":
        from .llm_providers.openai_provider import parse_with_openai
        try:
            return parse_with_openai(
                input_text=input_text,
                severity=severity,
                duration_hours=duration_hours,
                measurements=measurements,
            )
        except Exception as e:
            print(f"OpenAI parsing failed: {e}. Falling back to mock parser.")
    
    if PROVIDER == "groq":
        from .llm_providers.groq_provider import parse_with_groq
        try:
            return parse_with_groq(
                input_text=input_text,
                severity=severity,
                duration_hours=duration_hours,
                measurements=measurements,
            )
        except Exception as e:
            print(f"Groq parsing failed: {e}. Falling back to mock parser.")

    from .llm_parser_mock import parse_with_llm as mock_parse
    return mock_parse(
        input_text=input_text,
        severity=severity,
        duration_hours=duration_hours,
        measurements=measurements,
    )
