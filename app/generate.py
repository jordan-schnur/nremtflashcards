"""Format triaged questions into the three study artifacts.

Pure formatter — no AI, no network. Reads questions.json, routes each labeled
question by its label, and writes:

  out/flashcards.tsv      knowledge_gap -> Anki-importable (Front, Back, Tags)
  out/decision-rules.md   logic_priority -> NREMT priority/logic rules
  out/misread-patterns.md misread       -> test-taking patterns to watch

Artifact text is produced (AI-drafted, user-approved) during triage and stored
on each record; this step only formats what's there.
"""

from __future__ import annotations

import os
import re
from typing import Optional

from store import load

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "out")


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def _tags(r: dict) -> list[str]:
    tags = list(r.get("tags") or [])
    if r.get("category"):
        # first category segment as a coarse tag, e.g. "Cardiology & Resuscitation"
        tags.append(_slug(r["category"].split(",")[0]))
    return [t for t in dict.fromkeys(tags) if t]  # dedupe, drop empties


def _anki_field(s: str) -> str:
    """Sanitize a field for a tab-separated Anki import (tabs/newlines kill rows)."""
    return s.replace("\t", " ").replace("\r", " ").replace("\n", "<br>").strip()


def _artifact(r: dict) -> Optional[dict]:
    a = r.get("artifact")
    return a if isinstance(a, dict) and not a.get("_error") else None


def write_flashcards(records: list[dict]) -> int:
    rows = []
    for r in records:
        if r.get("label") != "knowledge_gap":
            continue
        a = _artifact(r)
        if not a or "front" not in a or "back" not in a:
            continue
        tags = " ".join(_tags(r))
        rows.append(f"{_anki_field(a['front'])}\t{_anki_field(a['back'])}\t{tags}")
    path = os.path.join(OUT_DIR, "flashcards.tsv")
    with open(path, "w") as fh:
        fh.write("#separator:tab\n#html:true\n#columns:Front\tBack\tTags\n#tags column:3\n")
        fh.write("\n".join(rows) + ("\n" if rows else ""))
    return len(rows)


def write_decision_rules(records: list[dict]) -> int:
    items = []
    for r in records:
        if r.get("label") != "logic_priority":
            continue
        a = _artifact(r)
        if not a:
            continue
        items.append((r, a))
    path = os.path.join(OUT_DIR, "decision-rules.md")
    with open(path, "w") as fh:
        fh.write("# NREMT Decision Rules (priority / logic)\n\n")
        fh.write("Principles distilled from questions you missed on logic, not knowledge.\n\n")
        for r, a in items:
            fh.write(f"## {a.get('principle', '(principle)')}\n\n")
            if a.get("situation"):
                fh.write(f"- **When:** {a['situation']}\n")
            if a.get("why"):
                fh.write(f"- **Why:** {a['why']}\n")
            tags = ", ".join(_tags(r))
            if tags:
                fh.write(f"- **Tags:** {tags}\n")
            fh.write(f"- _from: {r['category']} ({r['id']})_\n\n")
    return len(items)


def write_misread_patterns(records: list[dict]) -> int:
    items = []
    for r in records:
        if r.get("label") != "misread":
            continue
        a = _artifact(r)
        items.append((r, a))
    # Standing test-taking pattern: over-selection on "select the N" items.
    # These carry a content label (usually knowledge_gap) but share one fixable
    # habit worth surfacing here regardless of label — it's the highest-value
    # process fix in the set.
    over = [r for r in records if "over-selection" in (r.get("tags") or [])]

    path = os.path.join(OUT_DIR, "misread-patterns.md")
    with open(path, "w") as fh:
        fh.write("# Test-Taking Patterns\n\n")
        if over:
            fh.write("## Standing pattern: over-selection on \"select the N\" items\n\n")
            fh.write(
                f"You over-selected on **all {len(over)}** \"select the N\" (multi-answer) "
                "questions in this set — you picked more options than the question asked "
                "for. NREMT gives **no partial credit**, so one extra pick scores the whole "
                "question wrong.\n\n"
                "**The fix:** before submitting a select-multiple item, count that your "
                "number of selections equals the number asked for.\n\n"
                "Affected questions:\n\n"
            )
            for r in over:
                fh.write(f"- {r['category']} ({r['id']})\n")
            fh.write("\n")
        fh.write(
            "## Misread questions\n\n"
            "Questions you knew but misread (missed a key word in the stem). "
            "Review these before your next exam.\n\n"
        )
        if not items:
            fh.write("_None labeled as misread._\n\n")
        for r, a in items:
            fh.write(f"## {r['category']} — {r['id']}\n\n")
            if a and a.get("what_i_misread"):
                fh.write(f"- **Misread:** {a['what_i_misread']}\n")
            if a and a.get("the_trap"):
                fh.write(f"- **Watch for:** {a['the_trap']}\n")
            if r.get("notes"):
                fh.write(f"- **Note:** {r['notes']}\n")
            fh.write("\n")
        # quick tally of the recurring traps
        traps = [a.get("the_trap") for _, a in items if a and a.get("the_trap")]
        if traps:
            fh.write("---\n\n### Recurring traps\n\n")
            for t in traps:
                fh.write(f"- {t}\n")
    return len(items)


def generate() -> dict:
    os.makedirs(OUT_DIR, exist_ok=True)
    records = load()
    counts = {
        "flashcards": write_flashcards(records),
        "decision_rules": write_decision_rules(records),
        "misread_patterns": write_misread_patterns(records),
    }
    counts["untriaged"] = sum(1 for r in records if r.get("status") != "triaged")
    return counts


if __name__ == "__main__":
    c = generate()
    print(
        f"flashcards: {c['flashcards']}  decision-rules: {c['decision_rules']}  "
        f"misread: {c['misread_patterns']}  (untriaged remaining: {c['untriaged']})"
    )
    print(f"written to {os.path.normpath(OUT_DIR)}/")
