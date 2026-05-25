import logging
import re
from collections.abc import Iterable


SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9_\-]{12,}"),
    re.compile(r"Bearer\s+[A-Za-z0-9._\-]+", re.IGNORECASE),
    re.compile(r"https://[^\s]*webhook[^\s]*", re.IGNORECASE),
]


class SecretMaskingFilter(logging.Filter):
    def __init__(self, extra_values: Iterable[str] = ()) -> None:
        super().__init__()
        self.extra_values = [value for value in extra_values if value]

    def filter(self, record: logging.LogRecord) -> bool:
        message = record.getMessage()
        for pattern in SECRET_PATTERNS:
            message = pattern.sub("[REDACTED]", message)
        for value in self.extra_values:
            message = message.replace(value, "[REDACTED]")
        record.msg = message
        record.args = ()
        return True


def configure_logging(*secret_values: str) -> None:
    handler = logging.StreamHandler()
    handler.addFilter(SecretMaskingFilter(secret_values))
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))

    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(logging.INFO)
