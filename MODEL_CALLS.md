# Every model call

**Param 2 Embedding is the only AI model in this product.** There is no language model, speech model, re-ranker or
second embedding model, and no setting for one.

This page is generated from [`api/param2/purposes.py`](api/param2/purposes.py). The client refuses to send anything
whose purpose is not on this list, so the list is complete.

| Purpose | Used for | What is sent | When | Instruction |
|---|---|---|---|---|
| `memory.store` | Ask in any language | A memory's own words, so it can be found by meaning later. A family answer is read with the question it answers | When a memory is saved | none |
| `memory.ask` | Ask in any language; no-good-answer check | A question, compared with every memory the asker may see | When someone asks a question, and alongside intent.turn so she waits once, not twice | “Retrieve text based on user query.” |
| `intent.examples` | Understands what she wants | Labelled example sentences for each kind of request | Once at start-up, then cached | none |
| `intent.turn` | Understands what she wants | What she just said, compared with the labelled examples | On each turn, unless a fixed yes/no rule already answered it | none |
| `questions.repeat` | Asked again | A question, compared with her recent questions to spot the same one in other words | When she asks a question | none |
| `care.sentences` | Care notes in three languages | The fixed care sentences in Hindi, Kannada and English | Once at start-up, then cached | none |
| `care.note` | Care notes in three languages | A helper's note, matched to the fixed sentences | When a helper writes a note | none |
| `emergency.facts` | Emergency card | Fixed questions (spare key, allergies, doctor) used to suggest facts for family to confirm | When family prepares the card, never during an emergency | “Retrieve text based on user query.” |
| `visit.topics` | Doctor visit sheet | Topic descriptions (sleep, pain, food, mood) used to group the month's notes | Once at start-up, then cached | none |

## How a call is made

- One file talks to the model: [`api/param2/client.py`](api/param2/client.py). It sends `POST /v1/embeddings` with
  `model: param2-embedding`. Questions also carry the model card's query instruction; stored text carries none.
- Vectors are kept by a hash of the text, so the same sentence is not sent twice. When Amma asks Suraksha to forget
  something, its vector is deleted too.
- A short request that has no answer after 2.5 seconds is sent again (three times at most) and the first reply is used.
- If Param 2 cannot be reached, the product says so. It never falls back to another model.

## What never uses a model

Today's medicines, the fall question and the reading of her answer, the emergency card, privacy rules, reminders and
"the newest note wins" are ordinary code. Voice notes are recorded and played back, never transcribed.

## Check it yourself

- Open **How it works** (`/how/`) in the product: it lists live calls as they happen, with purpose and time, never words.
- `cd api && python -m pytest tests/test_no_hidden_models.py` searches the code for any other AI library or service.

AI coding tools (Claude Code) helped to write this code and its sample sentences. They are not part of the product.
