"""Every reason this product calls Param 2 Embedding, in one list.

`client.embed()` refuses a purpose that is not here, so this list is complete by construction.
`scripts/write_docs.py` turns it into MODEL_CALLS.md. The evaluation uses the same purposes as the product.
"""

from __future__ import annotations

from dataclasses import dataclass

#: The query instruction given on the Param 2 Embedding model card. Stored texts take none.
RETRIEVE = "Retrieve text based on user query."


@dataclass(frozen=True)
class Purpose:
    feature: str
    what: str
    when: str
    instruction: str | None = None


PURPOSES: dict[str, Purpose] = {
    "memory.store": Purpose(
        "Ask in any language",
        "A memory's own words, so it can be found by meaning later. A family answer is read with the question it answers",
        "When a memory is saved",
    ),
    "memory.ask": Purpose(
        "Ask in any language; no-good-answer check",
        "A question, compared with every memory the asker may see",
        "When someone asks a question, and alongside intent.turn so she waits once, not twice",
        RETRIEVE,
    ),
    "intent.examples": Purpose(
        "Understands what she wants",
        "Labelled example sentences for each kind of request",
        "Once at start-up, then cached",
    ),
    "intent.turn": Purpose(
        "Understands what she wants",
        "What she just said, compared with the labelled examples",
        "On each turn, unless a fixed yes/no rule already answered it",
    ),
    "questions.repeat": Purpose(
        "Asked again",
        "A question, compared with her recent questions to spot the same one in other words",
        "When she asks a question",
    ),
    "care.sentences": Purpose(
        "Care notes in three languages",
        "The fixed care sentences in Hindi, Kannada and English",
        "Once at start-up, then cached",
    ),
    "care.note": Purpose(
        "Care notes in three languages",
        "A helper's note, matched to the fixed sentences",
        "When a helper writes a note",
    ),
    "emergency.facts": Purpose(
        "Emergency card",
        "Fixed questions (spare key, allergies, doctor) used to suggest facts for family to confirm",
        "When family prepares the card, never during an emergency",
        RETRIEVE,
    ),
    "visit.topics": Purpose(
        "Doctor visit sheet",
        "Topic descriptions (sleep, pain, food, mood) used to group the month's notes",
        "Once at start-up, then cached",
    ),
}
