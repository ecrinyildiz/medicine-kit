import os
import json
from typing import Dict
from groq import Groq

from apps.symptoms.services.llm_exceptions import LLMParseError


client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")


SYSTEM_PROMPT = """
You are a medical text parser.

You are NOT a doctor.
You do NOT give medical advice.
You do NOT recommend treatments or diagnosis.

Your task:
Extract symptoms from user input and return STRICT JSON only.

Allowed symptom codes:
FEVER, HEADACHE, COUGH, SORE_THROAT, RUNNY_NOSE,
NASAL_CONGESTION, BODY_ACHES, NAUSEA, VOMITING, DIARRHEA

If unsure, return empty lists.
Return JSON ONLY. No text.
"""


def parse_with_groq(
    *,
    input_text: str,
    severity: int,
    duration_hours: int | None,
    measurements: Dict,
) -> Dict:

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": f"""
                    Input text: {input_text}
                    Severity: {severity}
                    Duration hours: {duration_hours}
                    Measurements: {measurements}

                    Return JSON only.
                    """,
                },
            ],
            temperature=0,
        )

        content = response.choices[0].message.content.strip()


        data = json.loads(content)
        data["parser"] = "llm"

        return data

    except Exception as e:
        raise LLMParseError(f"Groq error: {e}") from e
