"""Routing logic for TinyWorld summarization."""

from dataclasses import dataclass

from . import config


@dataclass
class RouteDecision:
    path: str
    complexity: float
    confidence: float


def decide_route(complexity: float) -> RouteDecision:
    if complexity <= config.COMPLEXITY_FASTPATH_MAX:
        return RouteDecision(path="fastpath", complexity=complexity, confidence=0.9)
    if complexity <= config.COMPLEXITY_RULE_MAX:
        return RouteDecision(path="heuristic", complexity=complexity, confidence=0.75)
    return RouteDecision(path="neural", complexity=complexity, confidence=0.6)
