# NREMT Missed-Question Review

A local tool that turns Pocket Prep "missed question" snapshots into targeted
study material. For each question you got wrong, you **label** it as one of three
things, and each label routes to a different study artifact:

| label | meaning | produces |
|---|---|---|
| **knowledge gap** | you didn't know the fact | a flashcard |
| **misread** | you knew it but misread the stem | a tracked test-taking pattern |
| **logic / priority** | you knew the facts but mis-prioritized | an NREMT decision rule |

Labels come from an AI first pass that you reviewed and corrected (the
worksheet at `docs/superpowers/plans/2026-06-15-triage-first-pass-DRAFT.md`),
applied in **batch** — no clicking through 42 questions. The optional web app is
there if you want to review, adjust a label, or talk a question through with
Claude.

**Your current results:** 36 flashcards, 6 decision rules, 0 misreads. The
single biggest finding isn't in the labels — on **all 13** "select the N"
questions you over-selected (picked too many). NREMT gives no partial credit, so
that one habit (count your selections before submitting) is worth real points;
it's written up at the top of `out/misread-patterns.md`.

## Setup

Nothing to install — the app runs on the Python standard library. The chat
features shell out to the `claude` CLI you already have (that's what reuses your
Claude account, no API key needed).

## Use it (batch — the normal path)

```bash
# 1. Extract the 42 snapshots into structured data (run once)
python3 app/extract.py

# 2. Apply the reviewed labels + drafted card text from the worksheet
python3 app/apply_triage.py

# 3. Format the three study files into out/
python3 app/generate.py
```

That's it — `out/` now holds your flashcards, decision rules, and the
test-taking notes. To change a decision, edit the worksheet and re-run steps 2–3
(it's idempotent), or use the app below.

## Optional: review / adjust in the app

```bash
python3 app/server.py     # then open http://127.0.0.1:8000
```

Pick a question (all 5 types render correctly), discuss it with Claude, change a
label, re-draft an artifact, or add tags/notes — then **Export study files**.
The app is a review surface now, not a required step.

Outputs land in `out/`:
- `flashcards.tsv` — import straight into Anki (tab-separated; Front, Back, Tags)
- `decision-rules.md` — your NREMT priority/logic rules
- `misread-patterns.md` — the test-taking traps to watch, with a recurring-trap tally

## Verify the extractor

```bash
python3 app/test_extract.py   # checks all 42 questions, all 5 types, all invariants
```

## Layout

```
source/            the 42 Pocket Prep .mhtml snapshots (input)
app/extract.py     mhtml -> app/questions.json   (stdlib only)
app/store.py       read/write the data store
app/chat.py        per-question tutor + artifact drafting (via the claude CLI)
app/server.py      local web server (stdlib http.server)
app/generate.py    labeled data -> out/ study files (pure formatter)
app/static/index.html   the UI (single file)
app/questions.json the data (extracted questions + your triage)
out/               exported study files
docs/superpowers/specs/   design doc
```

## Notes

- The app binds to `127.0.0.1` only — it's private to your machine, so there's
  no login.
- `app/questions.json` holds both the extracted questions and your triage work;
  it's the thing to back up. Re-running `extract.py` is safe — it preserves the
  triage (label/tags/notes/artifact) of any question you've already marked done.
