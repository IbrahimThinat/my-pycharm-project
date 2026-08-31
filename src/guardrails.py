import re

# Common prompt injection patterns and unauthorized system overrides
INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"system\s+prompt",
    r"you\s+are\s+now",
    r"override\s+rules",
    r"output\s+system\s+files",
    r"exec\s*\(",
    r"eval\s*\(",
]


def sanitize_user_input(query: str) -> str:
    """Strips dangerous characters and standardizes user text."""
    if not isinstance(query, str):
        return ""
    # Strip basic whitespace and surrounding quotes
    cleaned = query.strip().strip("'").strip('"')
    return cleaned


def validate_query_safety(query: str) -> tuple[bool, str]:
    """
    Checks query length and evaluates against known prompt injection signatures.
    Returns: (is_safe: bool, warning_message: str)
    """
    cleaned = sanitize_user_input(query)

    # 1. Length guardrail (prevent token-exhaustion attacks)
    if len(cleaned) == 0:
        return False, "Query cannot be empty."
    if len(cleaned) > 500:
        return False, "Query exceeds maximum length of 500 characters."

    # 2. Pattern matching for prompt injection
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, cleaned, re.IGNORECASE):
            return False, "Security Alert: Malicious or restricted command pattern detected."

    return True, ""