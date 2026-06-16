# NREMT Missed-Question Review Tool — Implementation Plan

_2026-06-15_

Derived from: [`docs/superpowers/specs/2026-06-15-nremt-flashcards-design.md`](../specs/2026-06-15-nremt-flashcards-design.md)

## Reality check

The design spec ends with **"Built and verified end-to-end on 2026-06-15."** A
read of the working tree confirms it: every component named in the spec exists,
the 42 snapshots are extracted, and the export pipeline produces all three output
files.

| component | file | lines | status |
|---|---|---|---|
| extractor (mhtml → json) | `app/extract.py` | 373 | ✅ built |
| extractor test | `app/test_extract.py` | 61 | ✅ built |
| data store | `app/store.py` | 68 | ✅ built |
| tutor / draft (claude CLI) | `app/chat.py` | 226 | ✅ built |
| local server | `app/server.py` | 142 | ✅ built |
| exporter (pure formatter) | `app/generate.py` | 140 | ✅ built |
| single-file UI | `app/static/index.html` | 351 | ✅ built |
| extracted data | `app/questions.json` | 42 records | ✅ present |
| exports | `out/flashcards.tsv`, `out/decision-rules.md`, `out/misread-patterns.md` | — | ✅ present (headers only — nothing triaged yet) |

So this is **not a build-from-scratch plan.** It is a plan to (a) reproduce and
verify the build deterministically, (b) document what exists, and (c) close the
hardening / next-step gaps the spec implies. The build phases below are recorded
as already-satisfied acceptance gates — useful for a fresh checkout, a reviewer,
or anyone reconstructing the system — followed by the genuinely open work.

## Convention note

No formal superpowers `/plan` command, skill, or plan template was found in this
project (no `.claude/commands/plan*`, no superpowers plugin, no existing
`docs/superpowers/plans/` directory or template, no `CLAUDE.md`). This plan
therefore follows the standard superpowers spec→plan convention: a dated
markdown file under `docs/superpowers/plans/` whose name mirrors the spec
(`2026-06-15-nremt-flashcards-plan.md`), broken into ordered phases, each with
scope, touched files, dependencies, and a verification/acceptance step.

---

## Phase 0 — Environment & ground truth _(verification only — already satisfied)_

**What:** Confirm the tool runs on a clean machine with zero install.

- Python 3 standard library only; no `pip install` (see `requirements.txt`).
- Chat/draft features shell out to an already-authenticated `claude` CLI.

**Files:** `requirements.txt`, `README.md`.

**Dependencies:** none.

**Acceptance:** `python3 --version` ≥ 3.8; `claude --version` resolves; repo
clones and runs without a virtualenv. ✅ Met.

---

## Phase 1 — Extraction: mhtml → `questions.json` _(built)_

**What:** Parse the 42 Pocket Prep `.mhtml` snapshots into structured records.
Each snapshot has a sidebar plus ONE fully rendered "reviewed" question; parse
only the reviewed one (anchored on `question-review__*` / `uikit-question__*`).
Per-type choice extraction for all five types (`mc` 22, `mcr` 13, `matrix` 5,
`mpmc` 1, `build_list` 1). Emit per-record fields: `id` (`questionSerial`),
`type`, `category`, `stem`, type-specific choices with correct/selected flags,
`explanation`, `reference`, `keywords`, plus triage fields (`status`, `label`,
`tags`, `notes`, `artifact`). Re-running must preserve existing triage.

**Files:** `app/extract.py` → writes `app/questions.json`. Input: `source/*.mhtml`.

**Dependencies:** Phase 0.

**Acceptance:** `python3 app/extract.py` produces 42 records; idempotent re-run
preserves triage on already-marked records. ✅ Built (42 records present).

---

## Phase 2 — Extractor test harness _(built)_

**What:** Assert all 42 questions parse, all 5 types are represented, and all
structural invariants hold (e.g. every record has ≥1 correct choice where
applicable, stable ids, no empty stems).

**Files:** `app/test_extract.py`.

**Dependencies:** Phase 1.

**Acceptance:** `python3 app/test_extract.py` exits 0 with all checks passing.
✅ Built. *(Run this as the regression gate for any extractor change.)*

---

## Phase 3 — Data store _(built)_

**What:** Load/save `questions.json` with **atomic writes** (temp file + rename)
so a crash can't corrupt the store; apply triage patches (label/tags/notes/
artifact/status) to a single record by id.

**Files:** `app/store.py`.

**Dependencies:** Phase 1 (schema).

**Acceptance:** Patch a record, reload, confirm the change persisted and other
records are untouched; interrupted write leaves the prior file intact. ✅ Built.

---

## Phase 4 — Tutor & artifact drafting via the `claude` CLI _(built)_

**What:** Build per-question tutor context and talk to Claude by shelling out to
the `claude` CLI in headless mode — reusing the user's existing login (no API
key, no pip install). Run lean and isolated: `--setting-sources ""` +
`--strict-mcp-config` so it ignores project `CLAUDE.md`/hooks/MCP. Support
streaming chat and a structured artifact draft (flashcard / decision-rule /
misread-pattern starter). Claude drafts; the student always approves.

**Files:** `app/chat.py`.

**Dependencies:** Phase 3 (reads question + writes drafted artifact via store);
`claude` CLI on PATH.

**Acceptance:** With `claude` authenticated, a question yields a streaming tutor
reply and a structured draft; with `claude` absent, the failure is handled
gracefully (clear error, no crash). ✅ Built (chat verified live).

---

## Phase 5 — Local server & JSON/SSE API _(built)_

**What:** stdlib `http.server` bound to `127.0.0.1:8000` (personal tool, no auth
gating). Serve the single-file UI and a small JSON/SSE API: list questions, get
one, post triage, stream chat, trigger export.

**Files:** `app/server.py` (serves `app/static/index.html`, calls `store.py`,
`chat.py`, `generate.py`).

**Dependencies:** Phases 3, 4, 6.

**Acceptance:** `python3 app/server.py` serves `http://127.0.0.1:8000`; endpoints
round-trip; SSE streams chat tokens. ✅ Built.

---

## Phase 6 — Exporter (pure formatter) _(built)_

**What:** Labeled records → the three output files, with **no AI** at this stage
(card text was written during triage):

- `out/flashcards.tsv` — Anki-importable, tab-separated (Front, Back, Tags), from
  `knowledge_gap` records.
- `out/decision-rules.md` — "if X, prioritize Y" rules, from `logic_priority`.
- `out/misread-patterns.md` — tracked traps with a recurring-trap tally, from
  `misread`.

**Files:** `app/generate.py` → writes `out/*`.

**Dependencies:** Phase 3 (reads labeled store).

**Acceptance:** `python3 app/generate.py` writes all three files; only the right
label routes to each; TSV imports cleanly into Anki. ✅ Built (all three files
present).

---

## Phase 7 — Single-file triage UI _(built)_

**What:** Vanilla-JS, no build step. Three panes: question list / question detail
(all 5 types render correctly) / triage + chat. Flow: pick a question → read →
optionally discuss with Claude → click a label → "Draft with Claude" → edit →
add tags/notes → "Save triage" → "Export study files".

**Files:** `app/static/index.html`.

**Dependencies:** Phase 5 (API).

**Acceptance:** Each of the 5 question types renders without layout breakage;
label + draft + save persists to `questions.json`; export button writes `out/`.
✅ Built.

---

## End-to-end acceptance _(spec's "verified end-to-end" — already met)_

A single pass that exercises the whole pipeline:

1. `python3 app/extract.py` → 42 records.
2. `python3 app/test_extract.py` → all pass.
3. `python3 app/server.py`, open `http://127.0.0.1:8000`, triage one question of
   each label type (draft + save).
4. `python3 app/generate.py` → all three `out/` files reflect the new triage.

✅ Reported passing on 2026-06-15.

---

## Remaining work — gaps, hardening & next steps

Everything above is built. The genuinely open items the spec implies or leaves
room for:

### Phase 8 — Do the triage pass (content work, not code)
**What:** The machine is built but **no questions have been triaged yet** — all
42 records are `status: untriaged` and the `out/` files contain only headers.
This is the whole point of the tool and the single highest-value remaining step.
**Files:** `app/questions.json` (via the UI), then `out/*` via export.
**Dependencies:** Phases 5–7 (all built).
**Acceptance:** Every missed question has a `status: done` with a label and an
approved artifact; `out/` regenerated; flashcards imported into Anki.

### Phase 9 — Robustness & failure-mode hardening
**What:** Make the daily-use paths fail loudly and safely:
`claude` CLI missing / not logged in / times out (clear UI error, no hang);
malformed or new-shape `.mhtml` (skip with a logged warning rather than a
silent miss); port 8000 already in use (clear message or fallback).
**Files:** `app/chat.py`, `app/extract.py`, `app/server.py`.
**Dependencies:** Phases 1, 4, 5.
**Acceptance:** Each failure is reproduced and yields a clear, non-crashing
message; add targeted tests where practical.

### Phase 10 — Test coverage beyond the extractor
**What:** `test_extract.py` covers extraction only. Add light tests for the
store (atomic write + triage-preserving round-trip) and the exporter (label
routing, TSV escaping of tabs/newlines, recurring-trap tally correctness).
**Files:** new `app/test_store.py`, `app/test_generate.py`.
**Dependencies:** Phases 3, 6.
**Acceptance:** New tests pass and run alongside the extractor test.

### Phase 11 — Backup & persistence hygiene
**What:** `questions.json` is the only thing holding triage work and the spec
calls it "the thing to back up." Decide and document a backup story; optionally
initialize git (no repo exists today) so triage is versioned. *Note: the spec
calls the store "git-friendly," but no `.git` exists — confirm with the user
before initializing, per their no-auto-commit preference.*
**Files:** `README.md`, optional `.gitignore` (exclude `source/*.mhtml` if the
snapshots shouldn't be committed; keep `questions.json` tracked).
**Dependencies:** none.
**Acceptance:** A documented, tested way to recover triage after data loss.

### Phase 12 — Documentation alignment
**What:** Keep `README.md` and this plan in sync with the code as Phases 8–11
land; record any schema or CLI-flag changes.
**Files:** `README.md`, this plan.
**Dependencies:** trails the others.
**Acceptance:** A new user can go from clone → triage → export using only the
README.

---

## Suggested order for the open work

Phase 8 (do the actual review — highest user value) → Phase 9 (harden the paths
you'll lean on during that pass) → Phase 10 (lock behavior with tests) →
Phase 11 (protect the resulting data) → Phase 12 (keep docs honest). Phases 9
and 10 can proceed in parallel with 8.
