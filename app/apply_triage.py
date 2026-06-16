"""Apply a reviewed triage pass to questions.json — no manual clicking.

Source of truth is the human-reviewed draft worksheet
(`docs/superpowers/plans/2026-06-15-triage-first-pass-DRAFT.md`): it carries, per
question, the committed label and the drafted artifact text (Front/Back for
knowledge_gap; Principle/When/Why for logic_priority). This script parses that
worksheet and writes the labels + artifacts straight into the store, so the
triage is done in batch instead of one-at-a-time in the web app.

Idempotent: re-running re-applies the same decisions. Edit the worksheet (or the
web app) to change a decision, then re-run.

Usage:  python3 app/apply_triage.py [worksheet.md]
"""

from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import store  # noqa: E402

DEFAULT_DRAFT = os.path.join(
    os.path.dirname(__file__), "..",
    "docs", "superpowers", "plans", "2026-06-15-triage-first-pass-DRAFT.md",
)

LABELS = ("knowledge_gap", "logic_priority", "misread")


def _field(block: str, name: str) -> str:
    """Grab the text of a `- **Name:** ...` bullet (single line)."""
    m = re.search(r"^- \*\*" + re.escape(name) + r":\*\*\s*(.+)$", block, re.MULTILINE)
    return m.group(1).strip() if m else ""


def parse_worksheet(path: str) -> dict[str, dict]:
    """Return {question_id: patch} parsed from the reviewed draft."""
    text = open(path, encoding="utf-8").read()
    # split into per-question sections at "### N · ID · type · category"
    sections = re.split(r"(?m)^### ", text)
    out: dict[str, dict] = {}
    num_to_id: dict[str, str] = {}
    for sec in sections:
        header = sec.splitlines()[0] if sec else ""
        parts = [p.strip() for p in header.split("·")]
        if len(parts) < 2 or not re.match(r"^\d+$", parts[0]):
            continue  # not a question section
        num, qid = parts[0], parts[1]
        num_to_id[num] = qid

        label = next((l for l in LABELS if f"**{l}**" in sec), None)
        if not label:
            continue

        tags, notes = [], []
        over = re.search(r"over-selected \((\d+) of (\d+)\)", sec)
        if over:
            tags.append("over-selection")
            notes.append(
                f"Over-selected ({over.group(1)} of {over.group(2)}). On "
                f"'select the N' items, count your selections before submitting."
            )
        # per-section borderline markers ("(borderline ...", "near-identical")
        if re.search(r"\(borderline|near-identical", sec):
            tags.append("borderline")

        if label == "knowledge_gap":
            artifact = {"front": _field(sec, "Front"), "back": _field(sec, "Back")}
        elif label == "logic_priority":
            artifact = {
                "situation": _field(sec, "When"),
                "principle": _field(sec, "Principle"),
                "why": _field(sec, "Why"),
            }
        else:  # misread
            artifact = {
                "what_i_misread": _field(sec, "What I misread"),
                "the_trap": _field(sec, "Watch for"),
            }

        out[qid] = {
            "status": "triaged",
            "label": label,
            "tags": tags,
            "notes": " ".join(notes),
            "artifact": artifact,
        }

    # Union in the worksheet's explicit "Low-confidence items" table row, which
    # lists borderline question NUMBERS (some, e.g. #14, are flagged only there
    # and not in their own section). Match the table line and map numbers->ids.
    for line in text.splitlines():
        if "Borderline" in line and "logic_priority" in line:
            for num in re.findall(r"\d+", line):
                qid = num_to_id.get(num)
                if qid and qid in out and "borderline" not in out[qid]["tags"]:
                    out[qid]["tags"].append("borderline")
            break
    return out


def apply(path: str) -> dict:
    patches = parse_worksheet(path)
    records = store.load()
    by_id = {r["id"]: r for r in records}

    applied, missing_artifact = 0, []
    for qid, patch in patches.items():
        r = by_id.get(qid)
        if not r:
            print(f"  ! worksheet id {qid} not in questions.json", file=sys.stderr)
            continue
        for k in ("status", "label", "tags", "notes", "artifact"):
            r[k] = patch[k]
        a = patch["artifact"]
        if not all(a.get(k) for k in a):
            missing_artifact.append(qid)
        applied += 1

    store.save(records)

    not_in_sheet = [r["id"] for r in records if r["id"] not in patches]
    counts: dict[str, int] = {}
    for r in records:
        if r.get("status") == "triaged":
            counts[r["label"]] = counts.get(r["label"], 0) + 1
    return {
        "applied": applied,
        "labels": counts,
        "not_in_worksheet": not_in_sheet,
        "missing_artifact_fields": missing_artifact,
    }


def main(argv: list[str]) -> int:
    path = argv[1] if len(argv) > 1 else DEFAULT_DRAFT
    if not os.path.exists(path):
        print(f"worksheet not found: {path}", file=sys.stderr)
        return 1
    res = apply(path)
    print(f"applied triage to {res['applied']} questions")
    print("  labels:", ", ".join(f"{k}={v}" for k, v in sorted(res["labels"].items())))
    if res["not_in_worksheet"]:
        print(f"  WARNING: {len(res['not_in_worksheet'])} questions not in worksheet:",
              ", ".join(res["not_in_worksheet"]))
    if res["missing_artifact_fields"]:
        print(f"  NOTE: {len(res['missing_artifact_fields'])} have empty artifact fields:",
              ", ".join(res["missing_artifact_fields"]))
    print("Next:  python3 app/generate.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
