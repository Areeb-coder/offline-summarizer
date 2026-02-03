"""Configuration defaults for TinyWorld summarization."""

MAX_TEXT_TOKENS = 512
MAX_TEXT_CHARS = 2048  # approximate 4 chars/token

# Routing thresholds
COMPLEXITY_FASTPATH_MAX = 0.30
COMPLEXITY_RULE_MAX = 0.60

# Summarization controls
DEFAULT_MAX_SENTENCES = 3
DEFAULT_MAX_CHARS = 500

# Safety
SUPPORTED_ENCODINGS = ["utf-8", "ascii", "latin-1", "utf-16"]
