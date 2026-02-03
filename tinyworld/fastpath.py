"""Fast-path components: dictionary + template hooks."""

import re
from typing import Optional


class FastPath:
    def __init__(self):
        self.dictionary = {
            "tl;dr": "Summary: Please see the main points above.",
        }
        self.templates = [
            (re.compile(r"^\s*abstract\s*:\s*(.+)$", re.IGNORECASE), 1),
        ]

    def summarize(self, text: str) -> Optional[str]:
        normalized = text.strip().lower()
        if normalized in self.dictionary:
            return self.dictionary[normalized]

        for pattern, group in self.templates:
            match = pattern.search(text)
            if match:
                return match.group(group)
        return None
