import hashlib
import re


TITLE_CHARS = re.compile(r"[^a-z0-9]+")


def normalize_title(title: str) -> str:
    return TITLE_CHARS.sub(" ", title.lower()).strip()


def hash_content(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()
