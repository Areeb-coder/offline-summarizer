"""Preprocessing: light language detection, tokenization, and complexity scoring."""

import re
from typing import Tuple


class LanguageDetector:
    def __init__(self):
        self.default_language = "en"

    def detect(self, text: str) -> Tuple[str, float]:
        if not text:
            return (self.default_language, 0.1)
        ascii_ratio = sum(1 for c in text if ord(c) < 128) / max(len(text), 1)
        confidence = 0.6 if ascii_ratio > 0.9 else 0.3
        return (self.default_language, confidence)


class ComplexityScorer:
    def __init__(self, common_vocab=None):
        self.common_vocab = common_vocab or set()
        self.subordinators = {
            "because",
            "although",
            "though",
            "while",
            "since",
            "unless",
            "if",
            "when",
            "where",
            "whereas",
            "as",
            "until",
            "before",
            "after",
        }
        self.weights = {
            "lexical_diversity": 0.25,
            "rare_word_ratio": 0.30,
            "avg_word_length": 0.15,
            "syntactic_complexity": 0.20,
            "punctuation_density": 0.10,
        }

    def score(self, text: str) -> float:
        words = re.findall(r"[A-Za-z']+", text.lower())
        if not words:
            return 0.0

        unique_words = len(set(words))
        lexical_diversity = min(unique_words / len(words), 1.0)

        if self.common_vocab:
            rare_count = sum(1 for w in words if w not in self.common_vocab)
            rare_word_ratio = min(rare_count / len(words), 1.0)
        else:
            rare_word_ratio = 0.5

        avg_len = sum(len(w) for w in words) / len(words)
        avg_word_length = min(avg_len / 15.0, 1.0)

        syntactic_complexity = self._compute_syntactic_complexity(text, words)
        punctuation_density = self._compute_punctuation_density(text, words)

        dimensions = {
            "lexical_diversity": lexical_diversity,
            "rare_word_ratio": rare_word_ratio,
            "avg_word_length": avg_word_length,
            "syntactic_complexity": syntactic_complexity,
            "punctuation_density": punctuation_density,
        }

        complexity = sum(dimensions[d] * self.weights[d] for d in dimensions)
        return complexity

    def _compute_syntactic_complexity(self, text: str, words):
        sub_count = sum(1 for w in words if w in self.subordinators)
        comma_count = text.count(",")
        semicolon_count = text.count(";")
        relative_pronouns = {"which", "that", "who", "whom", "whose", "where"}
        relative_count = sum(1 for w in words if w in relative_pronouns)
        complexity = (
            sub_count * 0.3
            + comma_count * 0.2
            + semicolon_count * 0.3
            + relative_count * 0.2
        ) / (len(words) + 1)
        return min(complexity, 1.0)

    def _compute_punctuation_density(self, text: str, words):
        punctuation = ",;:!?-()\""
        punct_count = sum(text.count(p) for p in punctuation)
        density = punct_count / (len(words) + 1)
        return min(density, 1.0)


def simple_tokenize(text: str):
    return re.findall(r"[A-Za-z']+", text.lower())


def load_common_vocab(path: str):
    vocab = set()
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                word = line.strip()
                if word:
                    vocab.add(word)
    except FileNotFoundError:
        pass
    return vocab
