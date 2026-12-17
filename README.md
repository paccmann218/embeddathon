<div align="center">

# Suraksha Yaad

**A family memory for an ageing parent, in the languages the family really speaks.**

Amma asks in Hindi. Her son answers in English. Her helper writes in Kannada.<br>
Suraksha finds the right note by meaning, and never makes one up.

[![AI model: Param 2 Embedding only](https://img.shields.io/badge/AI_model-Param_2_Embedding_only-d02a2a?style=flat-square)](MODEL_CALLS.md)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-33201a?style=flat-square&logo=python&logoColor=white)](api/)
[![FastAPI](https://img.shields.io/badge/FastAPI-server-33201a?style=flat-square&logo=fastapi&logoColor=white)](api/app.py)
[![Next.js 15](https://img.shields.io/badge/Next.js-15-33201a?style=flat-square&logo=nextdotjs&logoColor=white)](web/)
[![Wear OS](https://img.shields.io/badge/Wear_OS-Kotlin-33201a?style=flat-square&logo=kotlin&logoColor=white)](wear-os/)
[![Licence: Apache 2.0](https://img.shields.io/badge/licence-Apache_2.0-1a7f5a?style=flat-square)](LICENSE)

[Demo video](https://youtu.be/T489xCrjCf0) ·
[Slides](docs/Suraksha-Yaad.pdf) ·
[Walkthrough](#walkthrough) ·
[Features](#features) ·
[How it works](#how-it-works) ·
[AI pipeline](#the-ai-pipeline) ·
[Model calls](#every-model-call) ·
[Results](#results) ·
[Test queries](TEST_QUERIES.md) ·
[Languages](#languages-tested) ·
[Run it](#how-to-run-it) ·
[Team](#team)

<a href="https://youtu.be/T489xCrjCf0"><img src="docs/images/video.jpg" alt="Watch the demo video. Amma sits in her armchair with a tablet and asks in Hindi where the gas book is." width="100%"></a>

**[▶ Watch the 2-minute demo video](https://youtu.be/T489xCrjCf0)** &nbsp;·&nbsp; **[See the slides](docs/Suraksha-Yaad.pdf)**

Built for the **BharatGen Embeddathon 2026** by
[Naomi Andrea Pereira](https://github.com/paccmann218) and [Harshendra M](https://github.com/harshendram)

</div>

## At a glance

| | In short |
|---|---|
| **The problem** | What an ageing parent needs to know is spread across family members who write in different languages |
| **The product** | One shared memory: ask in your own language, get the words of the person who said it |
| **The AI** | Param 2 Embedding and no other model. It has nine listed purposes, led by cross-lingual semantic search |
| **The safety rule** | Retrieval without generation. Every answer is something a person said, or "nobody has told me" |
| **The evidence** | Right note ranked first for **88%** of unseen questions, against **22%** for keyword search. [Every test query](TEST_QUERIES.md) |
| **The check** | The evaluation runs again offline, with one command and no API key |

### Find what you need

| You want to know | Go to |
|---|---|
| What it does, and for whom | [What it does, and for whom](#what-it-does-and-for-whom) |
| How to run it | [How to run it](#how-to-run-it), with or without a key |
| Every model call | [Every model call](#every-model-call) and [MODEL_CALLS.md](MODEL_CALLS.md) |
| Results, and a comparison with keyword search | [Results](#results) and [EVALUATION.md](EVALUATION.md) |
| Our test queries, what came back, and how often it was right | [TEST_QUERIES.md](TEST_QUERIES.md), or the [spreadsheet](api/eval/test_queries.csv) |
| Languages tested | [Languages tested](#languages-tested) |
| The presentation | [PowerPoint with speaker notes](docs/Suraksha-Yaad.pptx), or [PDF](docs/Suraksha-Yaad.pdf) |
| Credits | [Credits](#credits) |

## What it does, and for whom

**Suraksha Yaad remembers the small, important facts of a home, and gives them back to an older parent in the words of the
person who said them.**

Amma lives in Bengaluru. Her son is in Pune, her daughter is in Delhi, and her helper speaks Kannada. Where the spare key
is, where the gas book went, that she is allergic to penicillin, whether she ate lunch: each person knows a part of it,
in a different language. So she phones and asks. When nobody picks up, she doesn't know.

| Who | What is hard today | What Suraksha Yaad gives them |
|---|---|---|
| **Amma**, the parent | She forgets small things, doesn't type English, and doesn't like to keep calling | She asks in her own words and language, and gets a real answer or an honest "nobody has told me" |
| **Rahul and Priya**, her children in other cities | The same questions, again and again, often at work | They answer once, in any language, and can add their voice |
| **Lakshmi**, her helper | What she notices each day gets lost between languages | She writes in Kannada. The family reads it in English or Hindi |
| **Whoever comes in an emergency** | Nobody knows who has the key, or about the allergy | One card, with facts the family has already confirmed |
| **Her doctor** | "How has she been?" gets a vague answer | Thirty days of notes by topic, with dates and the medicine log |

**Why this needs an embedding model, and not a chatbot or a search box**

- **Keyword search fails her.** A Hindi question and an English note share no words. In our test it found nothing at all for
  60% of the questions.
- **A chatbot is a risk.** It can sound certain and be wrong. For a key or an allergy, that is worse than no answer.
- **This is a search problem, not a writing problem.** The right sentence already exists, because someone in the family
  said it. The hard part is finding it across languages, and knowing when it isn't there. That is what we ask of Param 2.

## Walkthrough

<div align="center">
<img src="docs/images/walkthrough.gif" alt="Six steps: Amma asks in Hindi, Suraksha says nobody has told it, Rahul answers in English with his voice, and Amma finds his answer when she asks in other words." width="820">
</div>

Prefer to watch? See the [2-minute demo video](https://youtu.be/T489xCrjCf0). To try it yourself,
[start the product](#how-to-run-it), then choose **Try it as Amma**. It takes about a minute. No sign-in and no API key are
needed for these steps, and each visitor gets a private copy.

1. Press **Ask for her**. Suraksha says nobody has told it, and offers to ask Rahul.
2. Tap **हाँ, पूछिए** (Yes, ask). The question reaches Rahul's phone beside hers.
3. Press **Fill in an answer**, add a voice note if you like, and send it.
4. Press **Ask again**. The words are different, and she gets Rahul's answer, in **his own voice** if he recorded it.
5. Open **यह जवाब क्यों?** (Why this answer?) to see the score, the cut-offs and the runner-up.

Then switch to Lakshmi, send her Kannada note, and ask "Did she eat lunch?" in English on Rahul's phone.

## Features

| Feature | What Param 2 does | What ordinary code decides |
|---|---|---|
| **Ask in any language** | Finds the note closest in meaning | The newest note wins. Every answer shows who said it and when |
| **"Nobody has told me. Shall I ask Rahul?"** | Shows when nothing is close enough | Asks one person, once, only after she says yes |
| **"Did I take my tablet?"** | Understands what she is asking | The answer comes from the medicine log, never from the model |
| **Understands what she wants** | Compares her words with example sentences | If unsure, it asks her, and always offers help |
| **Care notes** | Matches a Kannada note to a fixed sentence in three languages | The helper picks. A sentence and its opposite are always shown together |
| **Emergency card** | Suggests which notes hold the key, allergies and doctor | Family confirms each fact beforehand. Missing facts say "not recorded" |
| **Doctor visit sheet** | Groups 30 days of notes by topic | Shows original words and dates, with no summary and no diagnosis |
| **Asked again** | Spots the same question in other words | After three times in a week, offers to pin the answer. Only she sees this |

There is also a fall check that runs on fixed rules, medicine reminders, consent rules she can change, and a
[Wear OS watch app](wear-os/README.md).

<table>
<tr>
<td width="50%" valign="top"><img src="docs/images/why.png" alt="Amma's question, Rahul's answer, and a panel showing a match score of 0.72 against a cut-off of 0.71"><br><b>Why this answer?</b> Every answer from her notes shows its score, the cut-offs and the next closest note.</td>
<td width="50%" valign="top"><img src="docs/images/care.png" alt="A Kannada note matched to fixed sentences, each shown in Kannada, Hindi and English"><br><b>Care notes.</b> Lakshmi writes in Kannada and picks the sentence that fits. Opposites are always listed together.</td>
</tr>
<tr>
<td width="50%" valign="top"><img src="docs/images/card.png" alt="The emergency card with a call 112 button, a confirmed spare key note, and facts waiting to be confirmed"><br><b>Emergency card.</b> The model suggests, a person confirms. Anything missing says "not recorded yet".</td>
<td width="50%" valign="top"><img src="docs/images/visit.png" alt="The doctor visit sheet with thirty days of notes grouped under food, how she felt and sleep"><br><b>Doctor visit sheet.</b> A month of notes grouped by topic, in the original words, with the medicine log.</td>
</tr>
</table>

## How it works

```mermaid
flowchart LR
  A["Amma<br/>tablet or watch"] -->|"asks, in Hindi"| T
  R["Rahul, Priya<br/>phone"] -->|"answer, in English"| T
  L["Lakshmi<br/>phone"] -->|"care notes, in Kannada"| T
  subgraph S ["FastAPI server"]
    T["What does she want?<br/>intent classification"] --> M["Semantic search<br/>and abstention"]
    T --> D["Medicines, falls, card<br/>fixed rules, no model"]
    M --> C["Consent rules<br/>Cedar policies"]
    M --> G["param2/client.py<br/>the only file that calls a model"]
  end
  G -->|"POST /v1/embeddings"| P[("Param 2<br/>Embedding")]
  G --- V[("Vector cache")]
```

### One question, from start to finish

```mermaid
sequenceDiagram
  participant A as Amma (Hindi)
  participant S as Suraksha
  participant P as Param 2 Embedding
  participant R as Rahul (English)
  A->>S: गैस की किताब कहाँ रखी है?
  S->>P: turn the question into a vector
  P-->>S: 2048 numbers
  S->>S: compare with every note she may see
  S-->>A: Nobody has told me. Shall I ask Rahul?
  A->>S: Yes
  S->>R: Amma asked where the gas book is
  R->>S: "In the second kitchen drawer…" and his voice
  A->>S: गैस वाली कॉपी किधर है?
  S->>P: turn the new wording into a vector
  P-->>S: 2048 numbers
  S-->>A: Rahul's words, his voice, the date, and why
```

## The AI pipeline

One model, used in many ways. Param 2 turns text into 2048 numbers that stand for its meaning. Everything after that is
arithmetic and plain code that anyone can read and test.

```mermaid
flowchart TB
  subgraph W ["When someone tells it something"]
    N["A note, in any language"] --> X["Add context<br/>the question it answers, the speaker's name"]
    X --> E1["Param 2 Embedding"] --> V[("2048 numbers,<br/>stored under a hash")]
  end
  subgraph Q ["When Amma says something"]
    H["Her words, in any language"] --> E2["Param 2 Embedding<br/>two vectors, fetched together"]
    E2 --> I["What does she want?<br/>159 labelled examples"]
    I -->|"a question"| F["Keep only notes<br/>she may see"]
    F --> S["Cosine similarity<br/>with every note"]
    S --> D{"Strong enough,<br/>or clearly ahead?"}
    D -->|"yes"| A["Her family's words,<br/>their voice, and why"]
    D -->|"a close race"| P["Is it one of these?"]
    D -->|"no"| U["Nobody has told me.<br/>Shall I ask Rahul?"]
  end
  V --> S
  U -->|"Rahul answers once"| N
```

The last arrow matters most. Every "I don't know" can become an answer, so the memory grows from the questions she really
asks.

| Step | What happens | Detail |
|---|---|---|
| **1. Tidy** | Extra spaces are removed. Nothing is translated or transliterated | Param 2 reads Hindi, Kannada, English and Hindi in English letters as they are |
| **2. Add context** | An answer is joined to the question it answers. "I" gets the speaker's name | Only for the model. People always see the original words |
| **3. Embed** | Param 2 returns 2048 numbers, scaled to length 1 | Questions carry the model card's instruction, "Retrieve text based on user query." Notes carry none |
| **4. Cache** | Each vector is stored under a SHA-256 hash of the text | The same sentence is never sent twice. Forgetting a note deletes its vector |
| **5. Understand** | Her words are compared with 159 examples of ten kinds of request | The shared average is subtracted, then each kind scores the mean of its three closest examples |
| **6. Check consent** | Notes the person may not see are removed **before** any comparison | Cedar policies, with each decision logged |
| **7. Compare** | Cosine similarity against every remaining note | An exact search. A family has hundreds of notes, so no approximate index is needed |
| **8. Decide** | Answer, ask, or admit it doesn't know | The cut-offs below |
| **9. Prefer the newest** | If two matching notes are about the same thing, the later one wins | "Same thing" means their own similarity is 0.781 or more |
| **10. Explain** | The score, the cut-offs and the runner-up are shown on request | "Why this answer?" |
| **11. Learn** | An unanswered question goes to one person, once. The reply becomes a note | The next wording of the question finds it |

### When it answers, and when it doesn't

The score is the cosine similarity between two Param 2 vectors, and nothing else.

| Best match | Outcome | She sees |
|---|---|---|
| 0.71 or more | **Found** | The note, who said it and when |
| 0.61 to 0.71, and at least 0.10 ahead of the next note | **Found** | The same |
| 0.61 to 0.71, with a rival close behind | **Unsure** | "Is it one of these?", with up to three notes |
| Below 0.61 | **Unknown** | "Nobody has told me. Shall I ask Rahul?" |

**How these numbers were chosen.** They were measured, not guessed. On the development half of the test set, each outcome
was given a worth: **+1** for the right note, **+0.5** for a short list that contains it, **+1** for "I don't know" when
nobody had told it, and **−2** for a wrong note, because misleading her is the worst outcome. We tried every combination of
the three cut-offs in steps of 0.005, took the middle of the best ones, and fixed them before scoring the other half.

### The techniques

| Technique | Where it is used | Code |
|---|---|---|
| **Cross-lingual semantic retrieval** | Exact nearest-neighbour search over dense 2048-number vectors. No translation step | [`memory/recall.py`](api/memory/recall.py) |
| **Selective prediction (abstention)** | Calibrated cut-offs and a lead over the runner-up decide between answering, asking and "I don't know" | [`memory/recall.py`](api/memory/recall.py) |
| **Few-shot intent classification** | 10 kinds of request from 159 example sentences. The average of the three closest, after removing what all examples share. No training | [`understand/intents.py`](api/understand/intents.py) |
| **Context-enriched embedding** | A short answer is embedded with the question it answers, and "I" with the speaker's name | [`memory/store.py`](api/memory/store.py) |
| **Cross-lingual sentence matching** | A free-form note is matched to 58 care sentences, each in Hindi, Kannada and English | [`care/notes.py`](api/care/notes.py) |
| **Semantic duplicate detection** | The same question in other words is counted as the same question | [`memory/questions.py`](api/memory/questions.py) |
| **Embedding-based topic grouping** | A month of notes is sorted under sleep, food, pain and mood | [`care/visit_sheet.py`](api/care/visit_sheet.py) |
| **Human in the loop** | People confirm every medicine entry, care sentence and emergency fact | [`emergency.py`](api/emergency.py) |

### Built to be dependable

- **One gateway.** A single file can reach the model, and it refuses any call whose purpose isn't on a published list.
- **No silent fallback.** If Param 2 can't be reached, the product says so. It never switches to another model.
- **Hedged requests.** A short request that stalls for 2.5 seconds is sent again, and the first reply wins.
- **Vector cache.** Vectors are stored under a SHA-256 hash of the text, so the same sentence is never sent twice.
- **Policy as code.** Who may see what is written in [Cedar](api/policy/base.cedar), and each decision is logged.
- **Private by default.** The model-call log holds purposes and timings, never her words.

More detail is in [ARCHITECTURE.md](ARCHITECTURE.md).

## Results

All numbers come from the half of the test set that was never used for tuning.

<div align="center">
<img src="docs/images/results.svg" alt="Share of questions where the right note ranked first. Param 2 reaches 93% in the same language, 93% across languages, 73% for Hindi in English letters and 88% overall. Keyword search reaches 60%, 0%, 27% and 22%." width="760">
<br><sub>Share of questions where the right note ranked first. Both methods searched the same 60 notes.</sub>
</div>

<br>

<!-- results:start -->
| Measure | Suraksha, with Param 2 | Keyword search (BM25) | Test items |
|---|:---:|:---:|:---:|
| **Right note ranked first** | **88%** | 22% | 60 |
| **Right note in the top three** | **100%** | 23% | 60 |
| She got the right note straight away | **55%** | 22% | 60 |
| She got a short list to choose from | **32%** | – | 60 |
| It showed nothing, although someone had told it | **12%** | 60% | 60 |
| **A wrong note was shown to her** | **2%** | 18% | 60 |
| **No answer existed, and it didn't show one** | **95%** | 65% | 20 |
| Request understood correctly | **78%** | – | 40 |
| Help offered when she called for help | **100%** | – | 4 |
| Right care sentence among those offered | **100%** | – | 15 |
<!-- results:end -->

**Compared with keyword search.** We used BM25, the formula behind most keyword search engines, with its usual settings. The
word matching in our earlier version finds the same 22%.

- **It finds what keywords can't.** Across languages, keyword search found none of the 30 answers, because two scripts share
  no words. Param 2 ranked 28 of the 30 first.
- **It misleads her far less.** Keyword search showed a wrong note for 11 of 60 questions. Suraksha did so once.
- **It knows when it doesn't know.** When no answer existed, keyword search still showed a note 7 times out of 20. Suraksha
  did so once.

### Test queries, and what came back

[TEST_QUERIES.md](TEST_QUERIES.md) lists **all 138 held-out test items**: 80 questions, 40 requests and 18 care notes. For each
one it shows what Suraksha returned and whether that was right. For every question, it also shows what keyword search
returned. A few of them, two misses included:

<!-- samples:start -->
| Asked in | Test query | Suraksha returned | Keyword search returned |
|---|---|---|---|
| Hindi | घर की दूसरी चाबी किसके पास है?<br><sub>Who has the other house key?</sub> | ✅ The right note (0.76): “The spare house key is with Mrs. Iyer on the first floor.” | ⚪ Nothing |
| Kannada | ಬ್ಯಾಂಕ್ ಪಾಸ್‌ಬುಕ್ ಎಲ್ಲಿದೆ?<br><sub>Where is the bank passbook?</sub> | ✅ The right note (0.78): “The bank passbook is kept under my sarees.” | ⚪ Nothing |
| English | Is the milkman on leave? | 🟡 “Is it one of these?” (0.62): “The milkman will not come for a week from tomorrow.” / “The lift is not working today.” | ⚪ Nothing |
| Hindi in English letters | doodh wala kitne din nahi aayega?<br><sub>How many days will the milkman not come?</sub> | ✅ The right note (0.71): “The milkman will not come for a week from tomorrow.” | ⚪ Nothing |
| Hindi | मेरा पासपोर्ट कहाँ है?<br><sub>Where is my passport?</sub> | ⚪ “Nobody has told me” (0.60) | ⚪ Nothing |
| English | Who can let us in if we are locked out? | ⚪ “Nobody has told me” (0.55) | ❌ A wrong note: “The television recharge runs out at the end of this month.” |
| Hindi | कार का बीमा कब ख़त्म होगा?<br><sub>When does the car insurance run out?</sub> | ❌ A wrong note (0.69): “The health insurance renewal is due in April.” | ❌ A wrong note: “The incense sticks have run out.” |
<!-- samples:end -->

The number in brackets is the match score. Notes are shown in English here, whatever language they were written in. The same
data is in a [spreadsheet](api/eval/test_queries.csv).

### How far to trust these numbers

- The test set is small and was drafted by an AI, so treat these as a first measurement. The 95% interval for the 88% is
  80% to 97%. "Help offered" rests on only four requests.
- The test half was never used for tuning, and different wordings of one question never cross between the halves.
- Holding back is deliberate. She gets a straight answer 55% of the time and a short list 32% of the time, so that a wrong
  note is rare.
- Vectors cut to 256 numbers did nearly as well (87%), which would take an eighth of the storage.

[EVALUATION.md](EVALUATION.md) has the method, the confidence intervals and the failures.

### What we learned about Param 2

| Finding | Before | After |
|---|---|---|
| **Short answers need their question.** "In the second drawer" never mentions the gas book | 0.53 | 0.73, read together with the question |
| **"I" needs a name.** "I will come home on Saturday" doesn't say who | 0.50 | 0.70, read with Priya's name |
| **A close race says more than a low score.** Wrong matches often score as high as right ones, but with a rival just behind | Wrong answers shown | None left on our development questions |
| **The query instruction helps.** We measured with and without it | 41 answered outright | 46 answered outright |

## Languages tested

Screens are in **Hindi, Kannada and English**. We measured questions in those three, and in **Hindi typed in English
letters**, the way many families write on their phones. The full test set holds:

<!-- languages:start -->
| Language | Notes | Questions | Requests | Care notes |
|---|:---:|:---:|:---:|:---:|
| Hindi | 18 | 40 | 18 | 12 |
| Kannada | 18 | 40 | 14 | 14 |
| English | 24 | 40 | 18 | 10 |
| Hindi in English letters | – | 40 | 14 | – |
| **In all** | **60** | **160** | **64** | **36** |

**Right note ranked first, by language pair (held-out half):**

| Asked in | Note in English | Note in Hindi | Note in Kannada |
|---|:---:|:---:|:---:|
| Hindi | 5 of 6 | 5 of 5 | 4 of 4 |
| Kannada | 5 of 6 | 5 of 5 | 4 of 4 |
| English | 5 of 6 | 5 of 5 | 4 of 4 |
| Hindi in English letters | 5 of 6 | 4 of 5 | 2 of 4 |
<!-- languages:end -->

**Also tried by hand.** Param 2 is built for 22 Indian languages and English. On 16 December we typed nine unprepared
questions in six more languages into the running product. This is a quick look, not a measurement:

| Language | Asked | What happened |
|---|---|---|
| Bengali | Who has the other house key? | ✅ Found the right note, written in Hindi (0.81) |
| Bengali | Who is the family doctor? | ⚪ Missed. It said nobody had told it (0.605, just under the cut-off) |
| Gujarati | When will Priya come? | ✅ Found the right note, written in English (0.71) |
| Marathi | Who is my doctor? | 🟡 Offered a short list with the right note |
| Marathi | Who has the bank locker? | ✅ Rightly said that nobody had told it |
| Tamil | Where are my glasses? | ⚪ Missed at first. ✅ Found in a second wording, after we reworded that sample note (0.70) |
| Telugu | Did I take my medicine? | ✅ Opened today's medicine log |
| Telugu | Tell me about my penicillin allergy | 🟡 Wasn't sure what was meant, so it asked |
| Punjabi | Was the milkman paid? | 🟡 Wasn't sure what was meant, so it asked |

## How it meets the judging criteria

| Criterion | Our answer | Check it yourself |
|---|---|---|
| **Useful, and serves India** | A home where three languages meet, for someone who doesn't type English | [The demo video](https://youtu.be/T489xCrjCf0) or [the walkthrough](#walkthrough) |
| **Works end to end** | Amma, family and helper screens, with real notes, questions and alerts between them | `python -m pytest` runs the whole story on recorded Param 2 vectors |
| **Quality of results** | Held-out test, a standard baseline, confidence intervals and every result published | `python -m eval.run` repeats the whole evaluation with no key |
| **Only Param 2** | One gateway, one published list of purposes | `python -m pytest tests/test_no_hidden_models.py`, or watch live calls at `/how/` |
| **Clearly explained** | "Why this answer?" under every answer from her notes | This page, [ARCHITECTURE.md](ARCHITECTURE.md) and [MODEL_CALLS.md](MODEL_CALLS.md) |

### Where to look, depending on what you care about

| If you care about | Look at |
|---|---|
| **The person using it** | [The demo video](https://youtu.be/T489xCrjCf0): she never types English, never signs in, and is never left with a guess |
| **The model** | [What we learned about Param 2](#what-we-learned-about-param-2), with scores before and after each change |
| **Indian languages** | [Languages tested](#languages-tested), with Hindi in English letters measured separately |
| **Honest measurement** | [TEST_QUERIES.md](TEST_QUERIES.md): every held-out item, misses included |
| **Safety and privacy** | [Responsible by design](#responsible-by-design) and the [consent rules](api/policy/base.cedar) |
| **Engineering** | [The AI pipeline](#the-ai-pipeline), [ARCHITECTURE.md](ARCHITECTURE.md) and over 100 automated tests |
| **Whether it could grow** | One open model, plain arithmetic and no vector database. Adding a phrase means adding one line to a file |

## Every model call

**Param 2 Embedding is the only AI model in the product.** There is no language model, speech model, re-ranker or second
embedding model. This table is generated from the code, and a test fails if the two ever differ.

<!-- calls:start -->
| Purpose | What is sent | When |
|---|---|---|
| `memory.store` | A memory's own words, so it can be found by meaning later. A family answer is read with the question it answers | When a memory is saved |
| `memory.ask` | A question, compared with every memory the asker may see | When someone asks a question, and alongside intent.turn so she waits once, not twice |
| `intent.examples` | Labelled example sentences for each kind of request | Once at start-up, then cached |
| `intent.turn` | What she just said, compared with the labelled examples | On each turn, unless a fixed yes/no rule already answered it |
| `questions.repeat` | A question, compared with her recent questions to spot the same one in other words | When she asks a question |
| `care.sentences` | The fixed care sentences in Hindi, Kannada and English | Once at start-up, then cached |
| `care.note` | A helper's note, matched to the fixed sentences | When a helper writes a note |
| `emergency.facts` | Fixed questions (spare key, allergies, doctor) used to suggest facts for family to confirm | When family prepares the card, never during an emergency |
| `visit.topics` | Topic descriptions (sleep, pain, food, mood) used to group the month's notes | Once at start-up, then cached |
<!-- calls:end -->

What never uses a model: today's medicines, the fall check, reminders, consent rules and "the newest note wins". Voice
notes are recorded and played back, never transcribed. Details are in [MODEL_CALLS.md](MODEL_CALLS.md).

## Responsible by design

| Principle | What it means here |
|---|---|
| **Nothing is invented** | No text is generated. Notes are shown in the words, and the language, they were written in |
| **Medicine** | Nothing enters the log without her tap. Questions about doses get a fixed reply: ask your family or doctor |
| **Her privacy** | Her own notes are hers. Family sees only what was written to be shared, and she can turn topics off |
| **Right to be forgotten** | Forgetting a note deletes the words and their vector |
| **Emergencies** | They never wait for a model. The fall check is fixed rules, and the card holds facts confirmed beforehand |
| **Practice mode** | This demo never phones or messages anyone, and says so on screen |
| **Invented people** | The family, notes and phone numbers in the demo are made up |

## How to run it

You need **Python 3.12** and **Node 20** or later.

```bash
git clone https://github.com/paccmann218/embeddathon.git
cd embeddathon

# 1. the website
cd web && npm ci && npx next build && cd ..

# 2. the server, which also serves the website
cd api
python -m venv .venv
source .venv/bin/activate          # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # optional: put your Param 2 key and API address in .env
python -m uvicorn server:server --port 8002
```

Open **http://localhost:8002**.

> [!NOTE]
> **No key?** The guided tour and its ready-made questions still work, because their real Param 2 vectors are recorded in
> `api/data/recorded_vectors.sqlite`. Anything you type yourself needs a Param 2 connection, and the product says so
> instead of guessing. Event API access was open until 6 pm on 17 December 2026, so typing freely after that needs your
> own Param 2 endpoint.

<details>
<summary><b>Settings</b></summary>

[`api/.env.example`](api/.env.example) holds variable names only. Real values go in `api/.env`, which git ignores, and a test
fails if a value or a key is ever added to the example.

| Variable in `api/.env` | Purpose | Default |
|---|---|---|
| `PARAM2_API_KEY` | Your key. It stays on the server and is never sent to the browser | empty |
| `PARAM2_BASE_URL` | The address that serves `/embeddings` | empty |
| `PARAM2_MODEL` | Model name | `param2-embedding` |
| `PARAM2_PATIENCE_S` | Seconds before a stalled short request is sent again | `2.5` |
| `PARAM2_TIMEOUT_S` | Seconds before a request gives up | `30` |
| `TURNS_PER_MINUTE` | Limit for each demo visitor | `30` |
| `SURAKSHA_VAPID_PUBLIC_KEY`, `SURAKSHA_VAPID_PRIVATE_KEY` | Optional browser notifications. Create them with `python -m scripts.gen_vapid` | empty |

</details>

<details>
<summary><b>Tests and evaluation</b></summary>

```bash
cd api
pip install -r requirements-dev.txt
python -m pytest              # over 100 tests, all offline
python -m eval.run            # the evaluation and TEST_QUERIES.md, offline
python -m eval.run --record   # fetch the vectors again (needs a key)
python -m scripts.write_docs  # rebuild the tables and chart on this page
```

The tests cover search and its cut-offs, consent, medicines, falls, the watch, the guided tour, a check for hidden models
and a check that this page matches the code.

</details>

<details>
<summary><b>Project structure</b></summary>

```text
api/
├── param2/        the model client, its cache and the list of purposes
├── memory/        notes, search, cut-offs, unanswered and repeated questions
├── understand/    what kind of request something is
├── care/          care notes in three languages, and the doctor visit sheet
├── policy/        consent rules in Cedar
├── proactive/     reminders and messages
├── notify/        browser notifications
├── eval/          the test set, keyword search baseline and scoring
├── data/          sample story, care sentences, example requests, recorded vectors
└── tests/
web/               Amma, family and helper screens, the tour and "How it works" (Next.js, React, Tailwind)
wear-os/           the watch app (Kotlin, Jetpack Compose)
docs/              the presentation, and pictures used on this page
TEST_QUERIES.md    every held-out test item and what came back
```

</details>

<details>
<summary><b>Main API routes</b></summary>

| Route | Purpose |
|---|---|
| `POST /api/say` | Anything Amma says: it works out what she wants, then acts |
| `POST /api/ask` | Family asks the shared notes a question |
| `POST /api/remember`, `GET /api/memories`, `DELETE /api/memories/{id}` | Add, list and forget notes |
| `POST /api/questions/{id}/ask`, `POST /api/questions/{id}/answer` | Send an unanswered question to family, and save the reply |
| `POST /api/care/suggest`, `POST /api/care/notes` | Match a helper's note, then save the chosen sentence |
| `GET /api/emergency/card`, `POST /api/emergency/confirm` | The emergency card and its confirmed facts |
| `GET /api/visit-sheet` | Thirty days of notes, by topic |
| `POST /api/watch/code`, `POST /api/watch/pair` | Connect a watch with a six-digit, one-use code |
| `GET /api/model-calls` | Live list of model calls, without any of her words |

</details>

## Limits and what comes next

| Today | Next |
|---|---|
| The Hindi and Kannada text was drafted by an AI and has not yet been checked by a native speaker | A review by Hindi and Kannada speakers |
| The test set is small | Questions written by real families |
| Screens are in Hindi, Kannada and English. Param 2 supports more Indian languages, which we have not measured | A measured test across those languages |
| Hindi typed in English letters is weaker, above all against Kannada notes | More examples of how people really type |
| The watch app builds but has not been tested on a real watch | Testing on a wrist |
| Typed questions depend on a hosted Param 2 API, which can take several seconds when busy | Our own copy of the open model |
| A note is shown in the language it was written in | Voice notes already help. Translation would need another model |

## Team

| Member | GitHub | Contribution |
|---|---|---|
| **Naomi Andrea Pereira** | [paccmann218](https://github.com/paccmann218) | Optimised the codebase and made the crucial decisions |
| **Harshendra M** | [harshendram](https://github.com/harshendram) | Helped choose the architecture and gave the project its head start |

## Contributing

Corrections to the Hindi and Kannada are especially welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) and our
[Code of Conduct](CODE_OF_CONDUCT.md) first.

## Earlier work

This project reuses parts of **Suraksha**, our own earlier project, with the organisers' approval.

| Reused and adapted | New for the Embeddathon |
|---|---|
| Storage, consent rules, reminders, messages, notifications, the fall script, interface style, the watch app | The Param 2 client and call registry, search by meaning and its cut-offs, questions to family, request understanding, care notes, emergency card, visit sheet, evaluation, guided tour, Kannada |

Every other AI service in the original (language, speech and document models) was removed.

## Credits

- [Param 2 Embedding](https://huggingface.co/bharatgenai/Param2-Embedding-1.4B) by BharatGen, Apache 2.0
- FastAPI, NumPy, httpx, moto, Cedar, Next.js, React, Tailwind CSS and Framer Motion
- Syne, Instrument Sans, JetBrains Mono and Noto Sans fonts (SIL Open Font License)
- Illustrations are SVG made for this project
- AI coding tools (Claude Code) helped write the code, the sample sentences, the test set, this page and the slides. They are not part
  of the product

## Licence

Copyright 2026 Naomi Andrea Pereira and Harshendra M. Licensed under [Apache 2.0](LICENSE), the same licence as Param 2
Embedding. See [NOTICE](NOTICE).
