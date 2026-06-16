"""Extract NREMT review questions from Pocket Prep .mhtml snapshots.

Each .mhtml is one missed question saved from study.pocketprep.com. A snapshot
contains a sidebar listing many question *stems* plus ONE fully-rendered
"reviewed" question (prompt + answer choices + explanation). We parse only the
reviewed question.

Five question types exist in the corpus, each with its own choice DOM:
  mc          single-answer multiple choice
  mcr         multiple-choice-response (select-all / "select the N")
  matrix      grid: each row item is assigned to a column category
  mpmc        multi-part multiple choice (several sub-questions in one)
  build_list  ordering: arrange items into the correct sequence

Stdlib only (email + re + html) — no third-party deps, no network.
"""

from __future__ import annotations

import email
import glob
import html as ihtml
import json
import os
import re
import sys
from typing import Optional


# --- low-level helpers -------------------------------------------------------

def load_html(path: str) -> tuple[str, Optional[str]]:
    """Return (decoded_html, content_location) for the html part of an mhtml."""
    msg = email.message_from_bytes(open(path, "rb").read())
    for part in msg.walk():
        if part.get_content_type() == "text/html":
            html = part.get_payload(decode=True).decode("utf-8", "replace")
            return html, part.get("Content-Location")
    return "", None


def strip(s: str) -> str:
    """Collapse an HTML fragment to clean visible text."""
    s = re.sub(r"<[^>]+>", " ", s)
    s = ihtml.unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def first_block(html: str, cls: str) -> Optional[str]:
    """Return the inner HTML of the first <div class="...cls..."> ... balanced.

    We walk the DOM by counting <div>/</div> from the opening tag so nested
    markup (icons, keyword spans) is captured fully.
    """
    m = re.search(r'<div[^>]*class="[^"]*' + re.escape(cls) + r'[^"]*"[^>]*>', html)
    if not m:
        return None
    start = m.end()
    depth = 1
    i = start
    for tok in re.finditer(r"<(/?)div\b[^>]*>", html[start:]):
        depth += -1 if tok.group(1) else 1
        if depth == 0:
            return html[start : start + tok.start()]
        i = start + tok.end()
    return html[start:]  # unbalanced fallback


def text_of(html: str, cls: str) -> str:
    blk = first_block(html, cls)
    return strip(blk) if blk else ""


# --- shared fields -----------------------------------------------------------

def extract_id(content_location: Optional[str]) -> Optional[str]:
    m = re.search(r"questionSerial=([A-Za-z0-9]+)", content_location or "")
    return m.group(1) if m else None


def extract_stem(html: str) -> str:
    return text_of(html, "uikit-question__prompt")


def extract_category(html: str) -> str:
    return text_of(html, "question-review__subject")


def extract_explanation(html: str) -> str:
    """The reviewed question's explanation.

    Pocket Prep renders the explanation under different classes depending on
    layout (mobile summary dropdown vs desktop right-side panel). Try the known
    containers in priority order and take the first non-empty one.
    """
    for cls in (
        "uikit-question-explanation__explanation-text",
        "summary-dropdown-explanation-text",
        "dropdown-explanation__dropdown-explanation-text",
    ):
        txt = text_of(html, cls)
        if txt:
            return txt
    return ""


def extract_reference(html: str) -> str:
    """Pocket Prep cites a source ("Reference: ...") under most explanations."""
    for cls in (
        "uikit-question-explanation__reference",
        "uikit-question-dropdown-explanation__dropdown-reference",
    ):
        txt = text_of(html, cls)
        if txt:
            return re.sub(r"^Reference:\s*", "", txt).strip()
    return ""


def extract_keywords(html: str) -> list[str]:
    """The glossary terms Pocket Prep highlights (free weak-area tags)."""
    kws = set()
    for m in re.finditer(r'aria-label="([^",]+), [^"]*Click for definition"', html):
        kws.add(m.group(1).strip())
    return sorted(kws)


def classify(html: str) -> str:
    for name, marker in (
        ("build_list", "uikit-question__build-list-choices-container"),
        ("matrix", "uikit-question__matrix-choices-container"),
        ("mpmc", "uikit-question__mpmc-choices-container"),
    ):
        if marker in html:
            return name
    if "uikit-question-choices-container__choice--mcr" in html:
        return "mcr"
    return "mc"


def _choices_region(html: str) -> str:
    """HTML from the choices block up to the explanation/summary."""
    i = html.find("uikit-question__choices")
    if i < 0:
        i = 0
    j = html.find("uikit-question-summary", i)
    return html[i : j if j > 0 else len(html)]


# --- per-type choice extraction ---------------------------------------------

def extract_mc_mcr(html: str) -> list[dict]:
    """mc + mcr: aria-label encodes correctness; <p> holds the clean text.

    Selection state (which option the user actually chose) is recorded for both:
    mc single-answer renders mark the chosen option with `aria-checked="true"`
    (and a `--incorrect`/`--correct` container modifier); mcr renders use
    `--strike` on a wrongly-chosen option and a checked checkbox on chosen ones.
    Both are captured below. (These are "missed question" review snapshots, so on
    mc the chosen option is always one of the incorrect ones.)
    """
    region = _choices_region(html)
    choices = []
    for m in re.finditer(
        r'<div[^>]*class="(uikit-question-choices-container__choice [^"]*)"[^>]*>(.*?)'
        r'aria-label="(Correct|Incorrect) Answer, ([^"]*)"(.*?)</div>\s*</div>',
        region,
        re.DOTALL,
    ):
        outer_class, _pre, verdict, aria_text, _post = m.groups()
        block = m.group(0)
        ptext = re.search(r"<p[^>]*>(.*?)</p>", block, re.DOTALL)
        text = strip(ptext.group(1)) if ptext else strip(aria_text)
        selected = ("--strike" in outer_class) or ('aria-checked="true"' in block) \
            or ("checkbox--checked" in block)
        choices.append(
            {"text": text, "correct": verdict == "Correct", "selected": selected}
        )
    return choices


def extract_matrix(html: str) -> dict:
    """matrix: rows assigned to column categories.

    The mobile variant is cleanest: per row we get the label, the user's
    selected category, and a correct/incorrect icon. For 2-column matrices we
    can infer the correct category when the row was answered wrong.
    """
    mi = html.find("uikit-question-mobile-matrix-choices-container")
    region = html[mi : html.find("uikit-question-summary", mi)] if mi > 0 else ""
    rows = []
    columns = set()
    for rc in re.finditer(
        r'mobile-matrix-choices-container__row-container.*?'
        r'(?=mobile-matrix-choices-container__row-container|$)',
        region,
        re.DOTALL,
    ):
        seg = rc.group(0)
        got_correct = "row-label-correct-icon" in seg and "row-label-incorrect-icon" not in seg
        label_m = re.search(r'row-label[^"]*"[^>]*>\s*([^<]+?)\s*<', seg)
        sel_m = re.search(r'selected-choice-labels[^"]*"[^>]*>(.*?)</div>', seg, re.DOTALL)
        label = strip(label_m.group(1)) if label_m else ""
        selected = strip(sel_m.group(1)) if sel_m else ""
        if not label:
            continue
        if selected:
            columns.add(selected)
        rows.append({"label": label, "selected": selected, "got_correct": got_correct})

    cols = sorted(columns)
    for r in rows:
        if r["got_correct"]:
            r["correct"] = r["selected"]
        elif len(cols) == 2 and r["selected"] in cols:
            r["correct"] = cols[0] if r["selected"] == cols[1] else cols[1]
        else:
            r["correct"] = None  # >2 columns & wrong: see explanation
    return {"columns": cols, "rows": rows}


def extract_mpmc(html: str) -> list[dict]:
    """mpmc: each part is a sub-question with its own selected answer."""
    i = html.find("uikit-question__mpmc-choices-container")
    region = html[i : html.find("uikit-question-summary", i)]
    labels = re.findall(
        r'mpmc-choices-container__part-label[^"]*"[^>]*>(.*?)</div>', region, re.DOTALL
    )
    selected = re.findall(
        r'mpmc-choices-container__selected-choice-text[^"]*"[^>]*>(.*?)</div>',
        region,
        re.DOTALL,
    )
    parts = []
    for idx, lab in enumerate(labels):
        seg_start = region.find(lab)
        seg = region[seg_start : seg_start + 1500]
        got_correct = "part-label-correct-icon" in seg and "part-label-incorrect-icon" not in seg
        parts.append(
            {
                "part": strip(lab),
                "selected": strip(selected[idx]) if idx < len(selected) else "",
                "got_correct": got_correct,
            }
        )
    return parts


def extract_build_list(html: str) -> dict:
    """build_list: items shown in the user's order + their correct positions."""
    i = html.find("uikit-question__build-list-choices-container")
    region = html[i : html.find("uikit-question-summary", i)]
    items = []
    for cc in re.finditer(
        r'build-list-choices-container__choice-container.*?'
        r'(?=build-list-choices-container__choice-container|$)',
        region,
        re.DOTALL,
    ):
        seg = cc.group(0)
        text_m = re.search(r'choice-text[^"]*"[^>]*>(.*?)</div>', seg, re.DOTALL)
        your_m = re.search(r'choice-number[^"]*"[^>]*>\s*([0-9]+)', seg)
        corr_m = re.search(r'correct-position-order-number[^"]*"[^>]*>\s*([0-9]+)', seg)
        if not text_m:
            continue
        items.append(
            {
                "text": strip(text_m.group(1)),
                "your_position": int(your_m.group(1)) if your_m else None,
                "correct_position": int(corr_m.group(1)) if corr_m else None,
            }
        )
    ordered = [it for it in items if it["correct_position"]]
    ordered.sort(key=lambda it: it["correct_position"])
    correct_sequence = [it["text"] for it in ordered]
    return {"items": items, "correct_sequence": correct_sequence}


# --- correct-answer summary (used to seed flashcards) ------------------------

def correct_summary(rec: dict) -> str:
    t = rec["type"]
    if t in ("mc", "mcr"):
        good = [c["text"] for c in rec["choices"] if c["correct"]]
        return "; ".join(good)
    if t == "matrix":
        return "; ".join(
            f"{r['label']} -> {r['correct'] or '(see explanation)'}"
            for r in rec["matrix"]["rows"]
        )
    if t == "mpmc":
        return " | ".join(p["part"] for p in rec["mpmc"])  # answers live in explanation
    if t == "build_list":
        return " -> ".join(rec["build_list"]["correct_sequence"])
    return ""


# --- top level ---------------------------------------------------------------

def extract_file(path: str) -> dict:
    html, loc = load_html(path)
    qtype = classify(html)
    rec = {
        "id": extract_id(loc) or os.path.basename(path),
        "source_file": os.path.basename(path),
        "url": loc,
        "type": qtype,
        "category": extract_category(html),
        "stem": extract_stem(html),
        "explanation": extract_explanation(html),
        "reference": extract_reference(html),
        "keywords": extract_keywords(html),
        # type-specific
        "choices": [],
        "matrix": None,
        "mpmc": None,
        "build_list": None,
        # triage fields (filled in by the web app)
        "status": "untriaged",   # untriaged | triaged
        "label": None,           # knowledge_gap | misread | logic_priority
        "tags": [],
        "notes": "",
        "artifact": None,        # the flashcard / rule / misread note
    }
    if qtype in ("mc", "mcr"):
        rec["choices"] = extract_mc_mcr(html)
    elif qtype == "matrix":
        rec["matrix"] = extract_matrix(html)
    elif qtype == "mpmc":
        rec["mpmc"] = extract_mpmc(html)
    elif qtype == "build_list":
        rec["build_list"] = extract_build_list(html)
    rec["correct_summary"] = correct_summary(rec)
    return rec


def main(argv: list[str]) -> int:
    src = argv[1] if len(argv) > 1 else "source"
    out = argv[2] if len(argv) > 2 else "app/questions.json"
    files = sorted(glob.glob(os.path.join(src, "*.mhtml")))
    if not files:
        print(f"no .mhtml files under {src!r}", file=sys.stderr)
        return 1
    records = [extract_file(f) for f in files]
    # stable order, de-dupe by id (keep first)
    seen, deduped = set(), []
    for r in records:
        if r["id"] in seen:
            continue
        seen.add(r["id"])
        deduped.append(r)
    # preserve any triage already done in a previous extract (merge by id)
    if os.path.exists(out):
        try:
            prev = {r["id"]: r for r in json.load(open(out))}
        except (json.JSONDecodeError, KeyError):
            prev = {}
        preserved = 0
        for r in deduped:
            old = prev.get(r["id"])
            if old and old.get("status") == "triaged":
                for k in ("status", "label", "tags", "notes", "artifact"):
                    if k in old:
                        r[k] = old[k]
                preserved += 1
        if preserved:
            print(f"preserved triage for {preserved} previously-labeled questions")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w") as fh:
        json.dump(deduped, fh, indent=2, ensure_ascii=False)
    print(f"extracted {len(deduped)} questions -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
