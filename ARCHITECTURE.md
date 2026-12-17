# Architecture

One server, one database, one model. The server also serves the website.

```mermaid
flowchart LR
  A["Amma's tablet or watch"] -->|text| T
  R["Rahul or Priya's phone"] -->|answers, questions| T
  L["Lakshmi's phone"] -->|Kannada care notes| T
  subgraph server ["Server (FastAPI)"]
    T["turn.py<br/>what does she want?"] --> M["memory/<br/>search, cut-offs, questions"]
    T --> D["medicines.py, emergency.py<br/>fixed rules, no model"]
    M --> C["policy/<br/>who may see what"]
    M --> G["param2/client.py<br/>the only file that calls a model"]
  end
  G -->|"POST /v1/embeddings"| P[("Param 2 Embedding")]
  G --- V[("Vectors, kept by hash")]
  M --- S[("Notes, questions, medicine log")]
```

## What happens when she asks something

1. **A fall question is open?** Fixed rules read her reply. No model is involved.
2. **What kind of request is it?** Param 2 turns her words into a vector. It is compared with about 160 example sentences
   (`data/intents.json`), and a label's score is the average of its three closest examples. If the top two are close, she
   is asked what she meant and offered help.
3. **If it's a question, search.** Only notes she may see are compared. The score is cosine similarity and nothing else.
4. **Decide.** There are three outcomes, with cut-offs measured on the development half of the test set:

   | Match | What she gets |
   |---|---|
   | Strong, or clearly ahead of the next note | The note, who said it, when, and their voice if they recorded it |
   | Fair, but a rival is close behind | "Is it one of these?" |
   | Weak | "Nobody has told me. Shall I ask Rahul?" |

5. **Newest wins.** If two matching notes are about the same thing, the later one is the answer, and the panel says which
   note it replaced.

Searching by plain arithmetic is enough here: a family has hundreds of notes, not millions, so there is no vector database.

## What Param 2 reads for a note

Usually the note's own words. There are two exceptions (`memory/store.py`, `meaning`), and neither changes what is shown:

- A family answer is read together with the question it answers.
- A note that says "I" or "my", from anyone but Amma, is read with that person's name.

## Where things are

| Folder | Contents |
|---|---|
| `api/param2/` | The model client, its cache and the list of every reason to call it |
| `api/memory/` | Notes, search, cut-offs, unanswered and repeated questions |
| `api/understand/` | What kind of request something is |
| `api/care/` | Care notes in three languages and the doctor visit sheet |
| `api/policy/` | Consent rules, written in Cedar and checked on every read |
| `api/proactive/`, `api/notify/` | Reminders, messages and browser notifications |
| `api/eval/` | Test set and scoring |
| `web/` | Amma, family and helper screens, the guided tour and "How it works" |
| `wear-os/` | The watch app |

## Choices we made

- **Fail loudly.** If Param 2 can't be reached, the product says so. It never falls back to another model or to word search.
- **Two calls at once, and a second try when one stalls.** Most of what she says is a question, so both vectors are
  fetched together. The event API sometimes stalls, so a short request with no answer after 2.5 seconds is sent again.
- **Recorded vectors.** Vectors for the test set, sample notes and guided tour ship with the code, so results can be
  reproduced and the tour runs without a key.
- **A private copy per visitor.** Each demo visitor has their own data, held in memory and removed later.

This demo keeps its data in memory. A real home would point the same storage code at DynamoDB (`store/repo.py`).
