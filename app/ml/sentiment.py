"""Guest feedback sentiment scoring.

A lexicon-based scorer with negation handling. It runs fully offline,
which keeps the site self-contained. It returns a label, a score and
per-aspect labels (food, service, ambience, price, speed) for one text.
"""
from __future__ import annotations

import re

POSITIVE = {
    "amazing": 2, "excellent": 2, "fantastic": 2, "delicious": 2,
    "perfect": 2, "loved": 2, "best": 2, "wonderful": 2, "great": 1.5,
    "good": 1, "tasty": 1.5, "fresh": 1, "friendly": 1.5, "quick": 1,
    "fast": 1, "clean": 1, "nice": 1, "happy": 1.5, "recommend": 1.5,
    "awesome": 2, "pleasant": 1, "cozy": 1, "generous": 1,
}
NEGATIVE = {
    "terrible": -2, "awful": -2, "horrible": -2, "worst": -2,
    "disgusting": -2, "rude": -2, "cold": -1.5, "slow": -1.5,
    "bad": -1.5, "poor": -1.5, "dirty": -2, "stale": -1.5,
    "bland": -1.5, "expensive": -1, "late": -1, "noisy": -1,
    "disappointed": -2, "waste": -2, "unfriendly": -2, "overpriced": -1.5,
}
NEGATIONS = {"not", "no", "never", "n't", "dont", "didnt", "isnt", "wasnt"}

ASPECT_KEYWORDS = {
    "food": ["food", "dish", "taste", "biryani", "karahi", "tikka", "kebab"],
    "service": ["service", "staff", "waiter", "manager", "behavior"],
    "ambience": ["ambience", "atmosphere", "music", "place", "environment"],
    "price": ["price", "bill", "expensive", "cheap", "cost", "overpriced"],
    "speed": ["slow", "fast", "quick", "late", "waiting", "time"],
}


def _score(text: str) -> float:
    tokens = re.findall(r"[a-z']+", text.lower())
    total, negate = 0.0, False
    for tok in tokens:
        if tok in NEGATIONS or tok.endswith("n't"):
            negate = True
            continue
        val = POSITIVE.get(tok, 0.0) + NEGATIVE.get(tok, 0.0)
        if val:
            total += -val if negate else val
            negate = False
    return total


def analyze_sentiment(text: str) -> dict:
    """Return label, confidence and per-aspect sentiment for one message."""
    raw = _score(text)
    label = "positive" if raw > 0.5 else "negative" if raw < -0.5 else "neutral"
    confidence = round(min(0.99, 0.55 + abs(raw) / 6.0), 2)

    aspects = {}
    lowered = text.lower()
    for aspect, words in ASPECT_KEYWORDS.items():
        if any(w in lowered for w in words):
            s = _score(" ".join(
                w for w in re.findall(r"[a-z']+", lowered)
                if w in POSITIVE or w in NEGATIVE
            ))
            aspects[aspect] = (
                "positive" if s > 0 else "negative" if s < 0 else "neutral"
            )
    return {
        "text": text,
        "label": label,
        "score": round(raw, 2),
        "confidence": confidence,
        "aspects": aspects,
    }
