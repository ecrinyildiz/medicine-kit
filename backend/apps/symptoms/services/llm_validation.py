ALLOWED_SYMPTOMS = {
    "FEVER",
    "HEADACHE",
    "COUGH",
    "SORE_THROAT",
    "RUNNY_NOSE",
    "NASAL_CONGESTION",
    "BODY_ACHES",
    "NAUSEA",
    "VOMITING",
    "DIARRHEA",
}


def is_valid_llm_frame(frame: dict) -> bool:
    if not isinstance(frame, dict):
        return False

    if "symptoms" not in frame or not isinstance(frame["symptoms"], list):
        return False

    if any(s not in ALLOWED_SYMPTOMS for s in frame["symptoms"]):
        return False

    if frame.get("confidence", {}).get("overall", 0) < 0.5:
        return False

    return True
