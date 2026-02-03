"""Neural model stub for future integration."""

from dataclasses import dataclass


@dataclass
class NeuralOutput:
    summary: str
    confidence: float


class NeuralSummarizer:
    def __init__(self):
        pass

    def summarize(self, text: str) -> NeuralOutput:
        return NeuralOutput(summary="", confidence=0.0)
