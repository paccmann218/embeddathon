# Contributing to Suraksha Yaad

Thank you for helping. This product is made for an older person at home, so being correct and honest matters more than
adding features. By taking part you agree to our [Code of Conduct](CODE_OF_CONDUCT.md).

## Good ways to help

- **Check the Hindi and Kannada.** This is the most useful thing a speaker can do, and it needs no coding. See
  [Language corrections](#language-corrections).
- **Add real questions** to the test set, in the words an older relative would use.
- **Report a wrong answer.** Include the question, the note it showed and the "Why this answer?" details.
- **Fix a bug or improve a screen.** For anything large, open an issue first so we can agree on the approach.

Please use invented names and facts in issues, tests and screenshots. Never post a real person's notes or health details.

## Set up

Follow the [steps to run it](README.md#how-to-run-it), then install the development tools:

```bash
cd api
pip install -r requirements-dev.txt
python -m pytest
```

You don't need an API key. The tests run on recorded vectors and a stand-in that lives only in the test folder.

## Rules that keep the product trustworthy

1. **Param 2 Embedding is the only AI model.** No other model, speech feature or AI service, not even as a fallback.
2. **Only `api/param2/client.py` calls the model.** A new reason to call it needs an entry in `api/param2/purposes.py`.
3. **Nothing is generated.** Show what a person said, or say that nobody has told us.
4. **If unsure, ask.** Never guess about medicines, allergies or emergencies.
5. **Her notes are hers.** Every new way of reading notes goes through the consent rules in `api/policy/`.
6. **No secrets in the repository.** Keys belong in `api/.env`, which git ignores.

Tests check rules 1 and 2, and look for a committed key.

## Language corrections

| What | File |
|---|---|
| Care sentences | `api/data/care_sentences.json` |
| Suraksha's replies | `api/data/replies.json` |
| Screen text | `web/src/lib/i18n.ts` |
| Watch text | `wear-os/app/src/main/java/org/suraksha/wear/ui/Words.kt` |

Choose words an older person would use at home over formal ones. In the pull request, say which language you checked and
whether you speak it natively.

## Changes that affect results

- Choose cut-offs on the development half only. Never tune on the test half.
- Don't add an example sentence that closely copies a test sentence.
- Run `python -m eval.run`, and report the result even if it got worse.
- Run `python -m scripts.write_docs` so the tables and the chart match. Don't edit those parts by hand.

## Before you open a pull request

```bash
# in api/
python -m ruff check . && python -m ruff format --check .
python -m pytest

# in web/
npm run typecheck && npm run lint && npx next build
```

- Keep each pull request to one change, and say what it does and why.
- Add a test for any new behaviour.
- For a visible change, include a screenshot at phone size.
- Credit any library, dataset or picture you add, along with its licence.
- If an AI tool helped, say so. You are responsible for checking what it wrote.

## Security problems

Please don't describe a security or privacy problem in a public issue. Open an issue that says only that you'd like to
report one, and a maintainer will arrange a private way to talk.

## Licence

By contributing, you agree that your work is released under the [Apache License 2.0](LICENSE).
