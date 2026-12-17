# Evaluation

Written by `python -m eval.run` from the recorded Param 2 vectors. Run it again and you get the same numbers, with no key.

## In short

- **Right memory first:** 88% (80 to 97) with Param 2, against 22% (12 to 33) with the word matching Suraksha used before.
- **Shown to her and wrong:** 2% (0 to 5) of questions that had an answer.
- **Said “I don't know” when nobody had told it:** 95% (85 to 100).

Brackets are 95% bootstrap intervals. The test half is small (60 answerable questions and 20 with no answer), so small differences mean little. The four wordings of each question are related, so the true uncertainty is somewhat wider than the brackets.

## What she actually sees

| Outcome, for questions with an answer | Share |
|---|---|
| The right memory | 55% (42 to 68) |
| “Is it one of these?” | 32% (20 to 43) |
| “Nobody has told me”, although someone had | 12% (5 to 20) |
| A wrong memory | 2% (0 to 5) |

## Compared with keyword search

The same questions and notes, given to BM25, the formula behind most keyword search engines, with its usual settings. It shows its best match whenever a word is shared.

| Measure | Param 2 | Keyword search (BM25) |
|---|---|---|
| Right note ranked first | 88% (80 to 97) | 22% (12 to 33) |
| Right note in the top three | 100% (100 to 100) | 23% (13 to 35) |
| A wrong note shown to her | 2% (0 to 5) | 18% (8 to 28) |
| Nothing shown, although someone had told it | 12% (5 to 20) | 60% (47 to 72) |
| No answer existed, and it didn't show one | 95% (85 to 100) | 65% (45 to 85) |

Every question, with what each method returned, is in [TEST_QUERIES.md](TEST_QUERIES.md).

## Search, by language

Right memory ranked first. “Hindi → English” means a Hindi question and an English note.

| Question → note | Questions | Param 2 | Word matching |
|---|---|---|---|
| English → English | 6 | 83% | 33% |
| English → Hindi | 5 | 100% | 0% |
| English → Kannada | 4 | 100% | 0% |
| Hindi → English | 6 | 83% | 0% |
| Hindi → Hindi | 5 | 100% | 100% |
| Hindi → Kannada | 4 | 100% | 0% |
| Romanised Hindi → English | 6 | 83% | 67% |
| Romanised Hindi → Hindi | 5 | 80% | 0% |
| Romanised Hindi → Kannada | 4 | 50% | 0% |
| Kannada → English | 6 | 83% | 0% |
| Kannada → Hindi | 5 | 100% | 0% |
| Kannada → Kannada | 4 | 100% | 50% |
| **All** | 60 | **88%** | **22%** |

In the top three: 100% (100 to 100) with Param 2, 23% (13 to 35) with word matching.

## Understanding a request

| Measure | Share |
|---|---|
| Understood correctly | 78% (65 to 90) |
| Not sure, so it asked her | 12% (2 to 22) |
| Misunderstood | 10% (2 to 20) |
| Calls for help where help was offered | 100% (100 to 100) |
| “Took it” and “didn't take it” swapped | 0% (0 to 0) |

A swap cannot change the medicine log: every entry needs her tap.

## Care notes

| Measure | Share |
|---|---|
| The right sentence ranked first | 73% (53 to 93) |
| The right sentence among those offered | 100% (100 to 100) |
| The opposite sentence ranked first | 21% (0 to 43) |
| Unrelated notes offered nothing | 100% (100 to 100) |

The opposite row is why a sentence and its opposite are always offered together.

## Shorter vectors

| Numbers per text | Right memory first | “I don't know” when it should |
|---|---|---|
| 2048 | 88% (80 to 97) | 95% (85 to 100) |
| 1024 | 87% (77 to 95) | 95% (85 to 100) |
| 512 | 88% (80 to 95) | 100% (100 to 100) |
| 256 | 87% (77 to 95) | 100% (100 to 100) |

Each size has its own cut-offs, chosen on its own development half. The product uses the full length.

## Where it fails

| Question | Wrongly shown | Score |
|---|---|---|
| बत्ती चली गई, टॉर्च कहाँ है? | अगरबत्ती ख़त्म हो गई है। | 0.776 |
| कार का बीमा कब ख़त्म होगा? | The health insurance renewal is due in April. | 0.689 |

| She said | She meant | It understood |
|---|---|---|
| मेरी दवाइयों का डिब्बा किसने रखा? | `ask_memory` | `medicine_question` |
| yaad rakhna ki doctor ne kal bulaya hai | `remember` | `ask_memory` |
| subah ki goli le chuki hoon kya? | `medicine_question` | `dose_question` |
| sugar ki goli abhi kha li | `medicine_taken` | `dose_question` |

## How it was done

- The set has 60 memories, 160 questions (40 with no answer), 64 requests and 36 care notes, in `api/eval/`.
- Cut-offs were chosen on the development half, where a wrong answer costs 2 times what a right one earns and a pick list that contains the answer earns 0.5. The test half was then scored with them fixed.
- After looking at mistakes on the development half, the search rule gained its “lead” test and more example requests were written. Any example that was nearly the same as a test request was taken out again, so the test half stays unseen.
- Facts are split between halves, so different wordings of one question never cross over. All 60 memories are searched in both halves.
- The cut-offs for “the same fact, updated” and for visit-sheet topics had too little data to split, so they are not separately tested.
- **The sentences were drafted by an AI (Claude) before any score was seen.** Who has checked them is noted at the top of each file. Sentences written by real families would be a harder and better test.

Cut-offs in use: show an answer at 0.71; from 0.61, show it only if it leads the next memory by 0.1, otherwise ask “is it one of these?”; same question at 0.631, care sentence at 0.66.

Vectors recorded 16 December 2026, 21:57 IST. Vector length 2048.
