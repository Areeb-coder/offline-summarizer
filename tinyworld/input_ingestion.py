"""Input ingestion with validation and normalization."""

import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from typing import Optional

from . import config


class ValidationError(Exception):
    pass


@dataclass
class NormalizedInput:
    text: str
    original_length: int
    normalized_length: int
    encoding: str
    input_type: str
    sanitization_applied: bool


class InputIngestionLayer:
    MAX_TEXT_TOKENS = config.MAX_TEXT_TOKENS
    MAX_TEXT_CHARS = config.MAX_TEXT_CHARS
    SUPPORTED_ENCODINGS = config.SUPPORTED_ENCODINGS

    def __init__(self):
        self.validation_stats = {
            "total_processed": 0,
            "rejected": 0,
            "sanitized": 0,
        }

    def ingest(self, raw_input, input_type="text", metadata: Optional[dict] = None):
        if input_type != "text":
            raise ValidationError(f"Unsupported input_type: {input_type}")

        try:
            result = self._ingest_text(raw_input)
            self.validation_stats["total_processed"] += 1
            return result
        except Exception:
            self.validation_stats["rejected"] += 1
            raise

    def _ingest_text(self, raw_input):
        if isinstance(raw_input, bytes):
            text = self._decode_bytes(raw_input)
        elif isinstance(raw_input, str):
            text = raw_input
        else:
            raise ValidationError(f"Unsupported type: {type(raw_input)}")

        if self._contains_malicious_patterns(text):
            raise ValidationError("Input contains potentially malicious patterns")

        text = unicodedata.normalize("NFC", text)
        text = self._remove_control_chars(text)
        text = self._normalize_whitespace(text)

        if len(text) == 0:
            raise ValidationError("Empty input after normalization")

        approx_tokens = len(text) / 4
        if approx_tokens > self.MAX_TEXT_TOKENS:
            text = text[: self.MAX_TEXT_CHARS]
            self.validation_stats["sanitized"] += 1

        return NormalizedInput(
            text=text,
            original_length=len(raw_input) if isinstance(raw_input, bytes) else len(raw_input),
            normalized_length=len(text),
            encoding="utf-8",
            input_type="text",
            sanitization_applied=self.validation_stats["sanitized"] > 0,
        )

    def _decode_bytes(self, raw_bytes):
        for encoding in self.SUPPORTED_ENCODINGS:
            try:
                return raw_bytes.decode(encoding)
            except (UnicodeDecodeError, LookupError):
                continue
        return raw_bytes.decode("utf-8", errors="replace")

    def _contains_malicious_patterns(self, text: str) -> bool:
        patterns = [
            r"<script[^>]*>",
            r"javascript:",
            r"on\w+\s*=",
            r"\.\.\/",
            r";\s*DROP",
            r"UNION\s+SELECT",
        ]
        text_lower = text.lower()
        for pattern in patterns:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return True

        if len(text) > 100:
            char_counts = Counter(text)
            most_common_count = char_counts.most_common(1)[0][1]
            if most_common_count / len(text) > 0.8:
                return True

        return False

    def _remove_control_chars(self, text: str) -> str:
        allowed = {"\n", "\t"}
        return "".join(
            c for c in text if c in allowed or not unicodedata.category(c).startswith("C")
        )

    def _normalize_whitespace(self, text: str) -> str:
        lines = text.split("\n")
        normalized_lines = []
        for line in lines:
            line = re.sub(r"[\t\r\f\v]", " ", line)
            line = re.sub(r" +", " ", line)
            line = line.strip()
            if line:
                normalized_lines.append(line)
        return "\n".join(normalized_lines)
