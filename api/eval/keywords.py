"""Plain keyword search, so there is something fair to compare Param 2 with.

BM25 with its usual settings (k1 = 1.5, b = 0.75), the formula behind most keyword search engines.
It uses the same word splitting and common-word list as Suraksha's earlier word matching
(memory/rank.py). Only the evaluation uses this: the product never falls back to keywords.
"""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Sequence
from typing import Any

from memory import rank

K1, B = 1.5, 0.75


class KeywordSearch:
    def __init__(self, memories: Sequence[dict[str, Any]]) -> None:
        self.memories = memories
        self.counts = [Counter(rank.words(m["text"])) for m in memories]
        self.lengths = [sum(c.values()) for c in self.counts]
        self.average = sum(self.lengths) / len(self.lengths)
        self.seen_in = Counter(w for c in self.counts for w in c)

    def search(self, question: str) -> list[dict[str, Any]]:
        """Memories sharing at least one word with the question, best first."""
        total, asked, scored = len(self.memories), rank.tokens(question), []
        for memory, count, length in zip(self.memories, self.counts, self.lengths, strict=True):
            score = 0.0
            for word in asked & count.keys():
                rarity = math.log(1 + (total - self.seen_in[word] + 0.5) / (self.seen_in[word] + 0.5))
                score += rarity * count[word] * (K1 + 1) / (count[word] + K1 * (1 - B + B * length / self.average))
            if score > 0:
                scored.append((score, memory))
        return [m for _, m in sorted(scored, key=lambda p: -p[0])]
