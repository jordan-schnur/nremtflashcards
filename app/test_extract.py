"""Verification harness for the extractor — run: python3 app/test_extract.py

Asserts the invariants that matter for every question type. Exits non-zero on
any failure so it can gate a re-extract.
"""

import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract  # noqa: E402

SRC = os.path.join(os.path.dirname(__file__), "..", "source")


def main() -> int:
    files = sorted(glob.glob(os.path.join(SRC, "*.mhtml")))
    assert files, f"no source files under {SRC}"
    recs = [extract.extract_file(f) for f in files]
    fails = []

    def check(cond, msg):
        if not cond:
            fails.append(msg)

    seen_types = set()
    for r in recs:
        sf = r["source_file"]
        seen_types.add(r["type"])
        check(r["id"] and r["id"] != sf, f"{sf}: missing questionSerial id")
        check(len(r["stem"]) > 10, f"{sf}: stem too short")
        check(len(r["explanation"]) > 20, f"{sf}: explanation too short")
        check(bool(r["category"]), f"{sf}: no category")
        if r["type"] in ("mc", "mcr"):
            check(len(r["choices"]) >= 2, f"{sf}: <2 choices")
            check(any(c["correct"] for c in r["choices"]), f"{sf}: no correct choice")
        if r["type"] == "mcr":
            check(sum(c["correct"] for c in r["choices"]) >= 2, f"{sf}: mcr with <2 correct")
        if r["type"] == "matrix":
            check(len(r["matrix"]["rows"]) >= 2, f"{sf}: matrix <2 rows")
            check(len(r["matrix"]["columns"]) >= 2, f"{sf}: matrix <2 columns")
        if r["type"] == "mpmc":
            check(len(r["mpmc"]) >= 1, f"{sf}: mpmc no parts")
        if r["type"] == "build_list":
            check(len(r["build_list"]["correct_sequence"]) >= 2, f"{sf}: build_list short")

    for t in ("mc", "mcr", "matrix", "mpmc", "build_list"):
        check(t in seen_types, f"type {t} not found in corpus")

    if fails:
        print(f"FAIL ({len(fails)}):")
        for f in fails:
            print("  -", f)
        return 1
    print(f"OK — {len(recs)} questions, all 5 types present, all invariants hold")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
