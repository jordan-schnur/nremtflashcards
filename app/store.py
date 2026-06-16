"""Read/write the questions.json data store.

Single JSON file, one record per question. Writes are atomic (temp file +
rename) so an interrupted save can't corrupt the store. Single-user, local —
no locking needed beyond that.
"""

from __future__ import annotations

import json
import os
import tempfile
from typing import Optional

DATA_PATH = os.path.join(os.path.dirname(__file__), "questions.json")

TRIAGE_FIELDS = {"status", "label", "tags", "notes", "artifact"}
VALID_LABELS = {"knowledge_gap", "misread", "logic_priority"}


def load() -> list[dict]:
    with open(DATA_PATH) as fh:
        return json.load(fh)


def save(records: list[dict]) -> None:
    d = os.path.dirname(DATA_PATH) or "."
    fd, tmp = tempfile.mkstemp(dir=d, suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as fh:
            json.dump(records, fh, indent=2, ensure_ascii=False)
        os.replace(tmp, DATA_PATH)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def get(qid: str) -> Optional[dict]:
    return next((r for r in load() if r["id"] == qid), None)


def update_triage(qid: str, patch: dict) -> Optional[dict]:
    """Apply a partial triage update to one question and persist."""
    records = load()
    for r in records:
        if r["id"] != qid:
            continue
        for k, v in patch.items():
            if k in TRIAGE_FIELDS:
                r[k] = v
        if r.get("label") and r["label"] not in VALID_LABELS:
            raise ValueError(f"invalid label: {r['label']}")
        save(records)
        return r
    return None


def summary(r: dict) -> dict:
    """Compact view for the list pane."""
    return {
        "id": r["id"],
        "type": r["type"],
        "category": r["category"],
        "stem": r["stem"],
        "status": r.get("status", "untriaged"),
        "label": r.get("label"),
        "tags": r.get("tags", []),
    }
