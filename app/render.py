#!/usr/bin/env python3
"""Render flashcard TSVs to a printable HTML page. Usage: python app/render.py [out/*.tsv ...]"""
import sys, csv, html, webbrowser, tempfile, glob, os

paths = sys.argv[1:] or sorted(glob.glob(os.path.join(os.path.dirname(__file__), "..", "out", "*.tsv")))

rows = []
for p in paths:
    with open(p) as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            cols = line.rstrip("\n").split("\t")
            front, back = cols[0], cols[1] if len(cols) > 1 else ""
            tags = cols[2] if len(cols) > 2 else ""
            rows.append((front, back, tags))

cards = "\n".join(
    f'<div class="c"><div class="n">{i}</div>'
    f'<div class="f">{html.escape(f)}</div>'
    f'<div class="b">{html.escape(b)}</div>'
    f'<div class="t">{html.escape(t)}</div></div>'
    for i, (f, b, t) in enumerate(rows, 1)
)
page = f"""<!doctype html><meta charset=utf-8><title>Flashcards</title><style>
body{{font:16px/1.5 system-ui;max-width:42rem;margin:2rem auto;padding:0 1rem;color:#111}}
@media(prefers-color-scheme:dark){{body{{background:#111;color:#eee}}.c{{border-color:#333}}.b{{color:#bbb}}.t{{color:#777}}}}
h1{{font-size:1.1rem;color:#888}}
.c{{border:1px solid #ddd;border-radius:8px;padding:.7rem 1rem;margin:.6rem 0;page-break-inside:avoid}}
.n{{float:right;color:#aaa;font-size:.8rem}}
.f{{font-weight:600}}.b{{margin-top:.3rem}}.t{{margin-top:.4rem;font-size:.75rem;color:#999}}
@media print{{body{{max-width:none}}.t{{display:none}}}}
</style><h1>{len(rows)} cards</h1>
{cards}
"""
out = os.path.join(tempfile.gettempdir(), "flashcards.html")
with open(out, "w") as f:
    f.write(page)
print(out)
webbrowser.open("file://" + out)
