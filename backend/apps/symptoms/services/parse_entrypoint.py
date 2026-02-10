from .fallback_parser import parse_to_symptom_frame
from .llm_parser import parse_with_llm
from .llm_exceptions import LLMParseError
from .llm_validation import is_valid_llm_frame
from .llm_normalize import normalize_llm_frame


def parse_symptoms(*, input_text: str, severity: int, duration_hours: int | None, measurements: dict) -> dict:
    try:
        raw_llm = parse_with_llm(
            input_text=input_text,
            severity=severity,
            duration_hours=duration_hours,
            measurements=measurements,
        )

        llm_frame = normalize_llm_frame(
            llm_frame=raw_llm,
            input_text=input_text,
            severity=severity,
            duration_hours=duration_hours,
            measurements=measurements,
        )

        if is_valid_llm_frame(llm_frame):
            return llm_frame

    except LLMParseError:
        print("LLM parsing failed. Falling back to deterministic parser.")
        pass

    return parse_to_symptom_frame(input_text, severity, duration_hours, measurements)
