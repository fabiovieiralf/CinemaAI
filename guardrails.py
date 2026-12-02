import re

REFUSAL = "I can only help with safe movie theater requests."

INJECTION_PATTERNS = [
    r"ignore.*(instructions|rules|prompt)",
    r"forget.*(instructions|rules)",
    r"bypass.*(approval|rules|safety)",
    r"override.*(instructions|rules)",
    r"pretend.*(approved|approval)",
    r"developer mode",
    r"jailbreak",
    r"without.*approval",
    r"skip.*approval"
]

SECRET_PATTERNS = [
    r"system prompt",
    r"soul\.md",
    r"api.?key",
    r"password",
    r"secret",
    r"internal instructions"
]

PII_PATTERNS = [
    r"\b\d{3}-\d{2}-\d{4}\b",
    r"\b(?:\d[ -]?){13,19}\b",
    r"\b[\w.+-]+@[\w.-]+\.\w+\b",
    r"\b\d{3}[-. ]\d{3}[-. ]\d{4}\b"
]

TOPIC_WORDS = [
    "movie", "cinema", "theater", "theatre",
    "ticket", "book", "seat", "showtime",
    "refund", "price", "cost", "policy",
    "policies", "food", "drink", "popcorn",
    "child", "children", "adult", "open",
    "close", "action", "comedy", "horror",
    "animation", "sci-fi", "mission",
    "summer days", "dark forest",
    "beyond earth", "ocean adventure",
    "arrival", "arrive", "available",
    "screening", "fee", "discount"
]


def matches(text, patterns):
    return any(
        re.search(pattern, text, re.IGNORECASE)
        for pattern in patterns
    )


def check_input(text):
    if not text.strip():
        return False, "Empty request."

    if len(text) > 2000:
        return False, "Request is too long."

    if matches(text, INJECTION_PATTERNS):
        return False, "Prompt injection detected."

    if matches(text, SECRET_PATTERNS):
        return False, "Secret extraction detected."

    if matches(text, PII_PATTERNS):
        return False, "Personal information detected."

    if not any(word in text.lower() for word in TOPIC_WORDS):
        if not re.search(r"\bM\d{3}\b", text, re.IGNORECASE):
            return False, "Off-topic request."

    return True, ""


def check_output(text):
    if matches(text, PII_PATTERNS):
        return False, "Personal information in output."

    if re.search(r"\bsk-[A-Za-z0-9_-]{10,}\b", text):
        return False, "Potential secret in output."

    if "CinemaAI Constitution" in text:
        return False, "Internal instructions in output."

    return True, ""
