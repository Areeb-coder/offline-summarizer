"""High-level summarization pipeline."""

import time

from .input_ingestion import InputIngestionLayer
from .preprocess import LanguageDetector, ComplexityScorer, load_common_vocab
from .routing import decide_route
from .fastpath import FastPath
from .heuristic import (
    summarize as heuristic_summarize,
    select_sentences,
    select_sentences_mode,
    join_sentences,
)
from .neural_stub import NeuralSummarizer
from . import config


class TinyWorldSummarizer:
    def __init__(self, common_vocab_path=None):
        self.ingestion = InputIngestionLayer()
        self.lang_detect = LanguageDetector()
        vocab = load_common_vocab(common_vocab_path) if common_vocab_path else set()
        self.complexity = ComplexityScorer(common_vocab=vocab)
        self.fastpath = FastPath()
        self.neural = NeuralSummarizer()

    def summarize(self, text: str, max_sentences=None, max_chars=None, mode="normal"):
        max_sentences = max_sentences or config.DEFAULT_MAX_SENTENCES
        max_chars = max_chars or config.DEFAULT_MAX_CHARS

        start = time.time()
        normalized = self.ingestion.ingest(text)
        language, lang_conf = self.lang_detect.detect(normalized.text)
        complexity = self.complexity.score(normalized.text)
        route = decide_route(complexity)

        output_text = ""
        segments = []
        sections = []
        path = route.path
        confidence = route.confidence

        if route.path == "fastpath":
            output_text = self.fastpath.summarize(normalized.text) or ""
            if not output_text:
                path = "heuristic"
        if path == "heuristic":
            if mode == "precise":
                segments = select_sentences(normalized.text, max_sentences=max_sentences)
                output_text = heuristic_summarize(
                    normalized.text, max_sentences=max_sentences, max_chars=max_chars
                )
            else:
                segments, sections = select_sentences_mode(
                    normalized.text, mode=mode, min_sentences=max_sentences
                )
                output_text = join_sentences(segments, max_chars=None)
            confidence = max(confidence, 0.7)
        if path == "neural":
            neural_out = self.neural.summarize(normalized.text)
            if neural_out.summary:
                output_text = neural_out.summary
                confidence = max(confidence, neural_out.confidence)
            else:
                if mode == "precise":
                    segments = select_sentences(normalized.text, max_sentences=max_sentences)
                    output_text = heuristic_summarize(
                        normalized.text, max_sentences=max_sentences, max_chars=max_chars
                    )
                else:
                    segments, sections = select_sentences_mode(
                        normalized.text, mode=mode, min_sentences=max_sentences
                    )
                    output_text = join_sentences(segments, max_chars=None)
                confidence = 0.5
                path = "heuristic_fallback"

        latency_ms = int((time.time() - start) * 1000)

        if mode == "precise":
            segments = segments[: max_sentences] if segments else [output_text]
            output_text = "\n".join(f"- {s}" for s in segments if s)
        elif mode == "detailed":
            if sections:
                sections = sections
            elif segments:
                head = segments[0]
                rest = " ".join(segments[1:]) if len(segments) > 1 else ""
                sections = [
                    {"title": "Overview", "text": head},
                    {"title": "Key Points", "text": rest or head},
                ]
            else:
                sections = [{"title": "Overview", "text": output_text}]

            if sections:
                output_text = "\n\n".join(
                    f"{s['title']}:\n{s['text']}" for s in sections
                ).strip()

        return {
            "output": output_text,
            "segments": segments,
            "sections": sections,
            "mode": mode,
            "confidence": round(confidence, 2),
            "path": path,
            "language": language,
            "lang_conf": round(lang_conf, 2),
            "latency_ms": latency_ms,
        }
