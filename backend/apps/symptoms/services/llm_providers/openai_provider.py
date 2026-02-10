import json
import os
from typing import Dict
from openai import OpenAI

from apps.symptoms.services.llm_exceptions import LLMParseError

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


SYSTEM_PROMPT = """
You are a medical text parser.

You are NOT a doctor.
You do NOT give medical advice.
You do NOT suggest treatments.

Your only task:
Extract symptoms from user input and return STRICT JSON.

Allowed symptom codes:
FEVER, HEADACHE, COUGH, SORE_THROAT, RUNNY_NOSE,
NASAL_CONGESTION, BODY_ACHES, NAUSEA, VOMITING, DIARRHEA

Return ONLY JSON.
If unsure, return empty lists.
"""


def parse_with_openai(
    *,
    input_text: str,
    severity: int,
    duration_hours: int | None,
    measurements: Dict,
) -> Dict:
    try:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": f"""
                    Input text: {input_text}

                    Severity: {severity}
                    Duration (hours): {duration_hours}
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
        raise LLMParseError(str(e))
