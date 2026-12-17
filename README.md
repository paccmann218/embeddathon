# Suraksha Yaad

**A family memory for an ageing parent.** Amma asks in Hindi. Her son answers in English. Her helper writes in Kannada.
Everyone finds the right note by meaning, in the words of the person who said it.

Built for the BharatGen Embeddathon 2026 by [Naomi Andrea Pereira](https://github.com/paccmann218) and
[Harshendra M](https://github.com/harshendram). **Param 2 Embedding is the only AI model in the product.**

## The problem

Amma lives in Bengaluru. Her son is in Pune, her daughter is in Delhi, and her helper speaks Kannada. The spare key, the
gas book, the penicillin allergy, whether she ate lunch: each person knows a part of it, in a different language. So she
phones and asks, and when nobody picks up, she doesn't know.

A chatbot could make up an answer. For a key or an allergy, that is worse than no answer.

## What it does

Amma asks where the gas book is. Nobody has told Suraksha, so it says so and offers to ask Rahul. He answers once, in
English, and can add his own voice. Next time she asks in different words, she gets **Rahul's words and Rahul's voice**.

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

Nothing is ever generated. Every answer is something a person said, or an honest "I don't know".

## Try it in 60 seconds

[Run it](#run-it), then choose **Try it as Amma**. No login is needed, no key is needed for these steps, and each visitor
gets a private copy.

1. Press **Ask for her**. Suraksha says nobody has told it, and offers to ask Rahul.
2. Tap **हाँ, पूछिए** (Yes, ask). The question reaches Rahul's phone beside hers.
3. Press **Fill in an answer**, add a voice note if you like, and send it.
4. Press **Ask again**. The words are different, and she gets Rahul's answer.
5. Open **यह जवाब क्यों?** (Why this answer?) to see the score, the cut-off and the runner-up.

Then switch to Lakshmi, send her Kannada note, and ask "Did she eat lunch?" in English on Rahul's phone.

## Results

Measured on questions that were never used for tuning. Full tables, failures and method are in
[EVALUATION.md](EVALUATION.md).

<!-- results:start -->
| Measure | Param 2 | Word matching (our earlier version) |
|---|---|---|
| Right note ranked first | **88%** | 22% |
| Right note in the top three | **100%** | 23% |
| She got the right note straight away | 55% | |
| She got a short list to choose from | 32% | |
| It said "nobody has told me", although someone had | 12% | |
| A wrong note shown to her | 2% | |
| Said "I don't know", or asked, when nobody had told it | 95% | |
| Request understood correctly | 78% | |
| Calls for help where help was offered | 100% | |
| Right care sentence among those offered | 100% | |
<!-- results:end -->

The test set is small and was drafted by an AI, so treat these as a first measurement, not a promise.

## How it meets the judging criteria

| Criterion | Where to look | How to check |
|---|---|---|
| Useful, and serves India | A home where three languages meet, for someone who doesn't type English | Steps 1 to 4 above |
| Works end to end | Amma, family and helper screens, with real notes, questions and alerts between them | `python -m pytest` runs the whole story on recorded Param 2 vectors |
| Quality of results | [EVALUATION.md](EVALUATION.md), including where it fails | `python -m eval.run` reproduces every number with no key |
| Only Param 2 | [MODEL_CALLS.md](MODEL_CALLS.md), generated from the code | Open `/how/` in the product and watch the live calls |
| Clearly explained | This page and [ARCHITECTURE.md](ARCHITECTURE.md) | "Why this answer?" under every reply |

## Every model call

All calls go to Param 2 Embedding, through one file ([`api/param2/client.py`](api/param2/client.py)).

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

Details, and what never uses a model, are in [MODEL_CALLS.md](MODEL_CALLS.md).

## What we learned about Param 2

- **Short answers need their question.** "In the second drawer" never mentions the gas book, so it scored 0.53
  against her next question. Read together with the question it answers, it scored 0.73.
- **"I" needs a name.** Priya's "I will come home on Saturday" scored 0.50 against "When is Priya coming?". Read with her
  name, it scored 0.70.
- **A close race matters more than a low score.** Wrong matches often score as high as right ones, but with a rival just
  behind. Asking "is it one of these?" in a close race removed every wrong answer on our development questions.
- **The query instruction is worth using.** Without it, fewer development questions were answered outright (41 against 46).

## Run it

You need Python 3.12 and Node 20 or later.

```bash
# 1. the website
cd web && npm ci && npx next build && cd ..

# 2. the server, which also serves the website
cd api
python -m venv .venv
source .venv/bin/activate                           # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                # add your Param 2 key and API address
python -m uvicorn server:server --port 8002
```

Open http://localhost:8002.

**Without a key,** the guided tour and its ready-made questions still work, because their real Param 2 vectors are
recorded in `api/data/recorded_vectors.sqlite`. Anything you type yourself needs a connection, and the product says so
instead of guessing.

```bash
pip install -r requirements-dev.txt
python -m pytest              # tests, offline
python -m eval.run            # the evaluation, offline
python -m eval.run --record   # fetch the vectors again (needs a key)
```

## Safety and privacy

- **Medicine:** nothing enters the log without her tap. Questions about doses get a fixed reply: ask your family or doctor.
- **Privacy:** her own notes are hers. Family sees only what was written to be shared, and she can turn topics off.
- **Forgetting** deletes the words and their vector.
- **Emergencies** never wait for a model. The fall question and the card are fixed rules and facts confirmed beforehand.
- **Practice mode:** this demo never phones or messages anyone, and says so on screen.

## Limits

- Hindi, Kannada and English screens. Questions can be asked in other Indian languages, but we haven't measured those.
- Romanised Hindi is weaker than Hindi script (see the table in the evaluation).
- A note is shown in the language it was written in. We don't translate, because that would need another model.
- The event API can take several seconds at busy times.
- The people, notes and phone numbers in the demo are invented.

## Team

| Member | GitHub | Contribution |
|---|---|---|
| **Naomi Andrea Pereira** | [paccmann218](https://github.com/paccmann218) | Optimised the codebase and made the crucial decisions |
| **Harshendra M** | [harshendram](https://github.com/harshendram) | Helped choose the architecture and gave the project its head start |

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
- AI coding tools (Claude Code) helped write the code, the sample sentences and the test set. They are not part of the product

Copyright 2026 Naomi Andrea Pereira and Harshendra M. Licensed under [Apache 2.0](LICENSE), the same licence as Param 2
Embedding. See [NOTICE](NOTICE).
