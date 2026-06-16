# NREMT Missed-Question Review Tool — Design

_2026-06-15_

## Goal

Turn 42 Pocket Prep "missed question" snapshots into targeted study material,
fastest path up from ~65%. The core move is **triage**: label every missed
question as one of three things, and route each label to a different study
artifact.

- **knowledge_gap** → a flashcard (a fact to drill)
- **misread** → a tracked test-taking pattern (not a flashcard — this is a
  discipline problem, and a content card would hide it)
- **logic_priority** → an NREMT decision-rule card (an "if X, prioritize Y"
  principle — the highest-yield class of fix)

Labeling is **student-owned but not hand-cranked**. The workflow that shipped:
an AI first pass proposes a label + drafted artifact for every question; the
student reviews and corrects it in a worksheet (`docs/superpowers/plans/
2026-06-15-triage-first-pass-DRAFT.md`); then `apply_triage.py` writes those
reviewed decisions into the store in **batch** — no clicking through 42
questions. The local web app remains as an optional surface to review a label,
re-draft an artifact, or talk a question through with Claude.

_(Original intent was per-question manual triage in the app; in practice the
AI-first-pass + worksheet review + batch apply got the student to a complete,
corrected triage far faster, so that became the primary path.)_

## Pipeline

```
source/*.mhtml ──extract.py──▶ app/questions.json ──triage web app──▶ labeled data
                                                                          │
                                                          generate.py (pure formatter)
                                                                          ▼
                                  out/flashcards.tsv · decision-rules.md · misread-patterns.md
```

## Data: the five question types

The corpus is **not** uniform multiple choice. Five types, all handled:

| type        | n  | shape                                              |
|-------------|----|----------------------------------------------------|
| `mc`        | 22 | single-answer multiple choice                      |
| `mcr`       | 13 | select-all / "select the N" (≥2 correct)           |
| `matrix`    | 5  | grid: each row item assigned to a column category  |
| `mpmc`      | 1  | multi-part: several sub-questions in one           |
| `build_list`| 1  | ordering: arrange items into the correct sequence  |

Each snapshot contains a sidebar of other questions' stems plus ONE fully
rendered "reviewed" question; we parse only the reviewed one (anchored on
`question-review__*` / `uikit-question__*` classes). Per-record fields: `id`
(stable `questionSerial`), `type`, `category`, `stem`, type-specific choices
(with correct/selected flags), `explanation`, `reference`, `keywords`, plus
triage fields (`status`, `label`, `tags`, `notes`, `artifact`).

## Components (each one job, clear interface)

- **`extract.py`** — stdlib only (`email` + `html.parser`), no network. mhtml →
  `questions.json`. Per-type choice extraction. Verified by `test_extract.py`.
- **`store.py`** — load/save `questions.json` (atomic writes), apply triage
  patches.
- **`chat.py`** — builds the per-question tutor context; talks to Claude by
  shelling out to the **`claude` CLI** in headless mode. This reuses the user's
  existing Claude login (no API key, no pip install), isolated with
  `--setting-sources ""` + `--strict-mcp-config` so it ignores project
  CLAUDE.md/hooks/MCP and runs lean. Streaming chat + structured artifact draft.
- **`server.py`** — stdlib `http.server`, binds `127.0.0.1:8000` (personal tool,
  no auth gating). Serves the UI and a small JSON/SSE API.
- **`generate.py`** — pure formatter (no AI): labeled records → the three output
  files. Flashcards as Anki-importable TSV; rules/patterns as Markdown.
- **`static/index.html`** — single-file vanilla-JS UI (three panes: list /
  question / triage+chat). No build step.

## Key decisions & alternatives

- **Three routed outputs, not flashcards-for-everything.** A misread is a
  test-taking issue; a logic miss is a decision rule. Routing matches how you
  actually improve from 65%.
- **Card text written during triage** (Claude drafts, student approves), not at
  export. Keeps the student engaged with the artifact and keeps `generate.py` a
  pure formatter. Alternative (batch-generate at export) rejected — it
  disengages the student.
- **`claude` CLI backend, not the Anthropic SDK or full Agent SDK.** The plain
  SDK needs its own credentials (an API key or `ant auth login` profile) and
  does not transparently reuse a Claude Code login. The CLI is already
  authenticated, so it's the most reliable "reuse my Claude account" path and
  adds zero dependencies. The full Agent SDK (tools, agent loop) is heavier than
  a focused tutor chat needs.
- **Single `questions.json` store**, not SQLite/per-file. ~42 rows, git-friendly,
  trivially inspectable.
- **Manual labeling, AI-assisted.** Claude helps reason but never assigns the
  label.

## Status

Built and verified end-to-end on 2026-06-15: extraction (all 5 types, all
invariants), triage write/read, draft, streaming chat (live via the user's
Claude login), and export routing all pass.
