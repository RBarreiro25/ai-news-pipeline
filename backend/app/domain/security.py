import re


PROMPT_INJECTION_PATTERNS = [
    re.compile(r"\bignore (all )?(previous|prior|above) instructions\b", re.IGNORECASE),
    re.compile(r"\byou are now\b", re.IGNORECASE),
    re.compile(r"\bsystem\s*:", re.IGNORECASE),
    re.compile(r"\bdeveloper\s*:", re.IGNORECASE),
    re.compile(r"\bassistant\s*:", re.IGNORECASE),
    re.compile(r"\bdisregard (the )?(system|developer) prompt\b", re.IGNORECASE),
    re.compile(r"\breveal (your )?(prompt|instructions|system message)\b", re.IGNORECASE),
]

HIDDEN_CONTROL_CHARS = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2060-\u206f]")
CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def has_prompt_injection_risk(text: str) -> bool:
    if HIDDEN_CONTROL_CHARS.search(text):
        return True
    return any(pattern.search(text) for pattern in PROMPT_INJECTION_PATTERNS)


def sanitize_text(text: str, max_chars: int = 12000) -> str:
    return CONTROL_CHARS.sub("", text).strip()[:max_chars]


def wrap_untrusted_article(text: str, max_chars: int = 12000) -> str:
    sanitized = sanitize_text(text, max_chars)
    return f"<<<UNTRUSTED_ARTICLE>>>\n{sanitized}\n<<<END_UNTRUSTED_ARTICLE>>>"
