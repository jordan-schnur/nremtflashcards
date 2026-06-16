"""Claude-backed tutoring + artifact drafting for one reviewed question.

Backend: shells out to the `claude` CLI (Claude Code) in headless mode. This
reuses your existing Claude login directly — no API key, no extra pip install,
no separate OAuth. It's the lightest "reuse my Claude account" path: the CLI is
already authenticated on the machine you run Claude Code from.

We isolate each call with `--setting-sources ""` and `--strict-mcp-config` so it
ignores this project's CLAUDE.md, hooks, skills, and MCP servers — auth still
applies, but the tutor runs lean (a few thousand input tokens, not ~18k) with a
focused system prompt instead of the full Claude Code persona.

If the `claude` CLI isn't on PATH the triage app still runs; only chat/draft are
disabled and report a clear message.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from typing import Iterator, Optional

MODEL = "claude-opus-4-8"


def _claude_bin() -> Optional[str]:
    return shutil.which("claude")


def available() -> tuple[bool, Optional[str]]:
    if _claude_bin():
        return True, None
    return False, "The `claude` CLI isn't on PATH. Install Claude Code and log in to enable chat."


def _base_args(system: str, stream: bool) -> list[str]:
    args = [
        _claude_bin(), "-p",
        "--model", MODEL,
        "--system-prompt", system,
        "--setting-sources", "",      # ignore CLAUDE.md / hooks / skills / settings
        "--strict-mcp-config",        # no MCP servers
        "--disable-slash-commands",
    ]
    if stream:
        args += ["--output-format", "stream-json", "--include-partial-messages", "--verbose"]
    else:
        args += ["--output-format", "json"]
    return args


# --- per-question context ----------------------------------------------------

def build_context(r: dict) -> str:
    """A complete, type-aware description of the missed question for Claude."""
    lines = [
        f"Question type: {r['type']}",
        f"Category: {r['category']}",
        "",
        "STEM:",
        r["stem"],
        "",
    ]
    t = r["type"]
    if t in ("mc", "mcr"):
        lines.append("ANSWER CHOICES (X = correct, [you] = you selected it):")
        for c in r["choices"]:
            mark = "X" if c["correct"] else " "
            you = " [you]" if c.get("selected") else ""
            lines.append(f"  {mark} {c['text']}{you}")
    elif t == "matrix":
        lines.append(f"MATRIX -- assign each item to one of: {', '.join(r['matrix']['columns'])}")
        for row in r["matrix"]["rows"]:
            ok = "correct" if row["got_correct"] else "WRONG"
            lines.append(
                f"  - {row['label']}\n      you: {row['selected']} ({ok}); "
                f"correct: {row['correct'] or 'see explanation'}"
            )
    elif t == "mpmc":
        lines.append("MULTI-PART -- each part is its own sub-question:")
        for p in r["mpmc"]:
            ok = "correct" if p["got_correct"] else "WRONG"
            lines.append(f"  - {p['part']}\n      you: {p['selected']} ({ok})")
        lines.append("  (the correct answer for each part is in the explanation)")
    elif t == "build_list":
        lines.append("ORDERING -- correct sequence:")
        for i, s in enumerate(r["build_list"]["correct_sequence"], 1):
            lines.append(f"  {i}. {s}")
    lines += ["", "EXPLANATION:", r["explanation"]]
    if r.get("reference"):
        lines += ["", f"Reference: {r['reference']}"]
    return "\n".join(lines)


SYSTEM_PROMPT = """You are an NREMT exam tutor helping a student who is studying \
the questions they got wrong, working up from ~65% toward passing. You are given \
one missed question with its full context, the student's answer, and the official \
explanation.

Your job is to help the student genuinely understand THIS question: the testable \
concept, why the correct answer is correct, why their answer was wrong, and any \
NREMT priority/logic principle at play (scene safety before care, ABCs, treat the \
patient not the monitor, life threats first, BSI/standard precautions, etc.).

The student classifies each miss as one of three things, and decides this \
themselves -- do NOT pick the label for them, but help them reason about which it is:
  - knowledge_gap: they didn't know the underlying fact.
  - misread: they knew it but misread the stem (missed "EXCEPT", "most/least", \
"first", "Select the three", a key vital sign).
  - logic_priority: they knew the facts but mis-applied NREMT priority/ordering.

Be concise and concrete. Lead with the answer to what they asked. Use plain \
language an EMT student knows. Do not use tools or write files -- just answer."""


def _full_system(record: dict) -> str:
    return SYSTEM_PROMPT + "\n\n--- QUESTION CONTEXT ---\n" + build_context(record)


def _render_prompt(messages: list[dict]) -> str:
    """Flatten the chat history into one prompt (stateless, like the Messages API)."""
    if not messages:
        return "Help me understand this question."
    if len(messages) == 1:
        return messages[0]["content"]
    parts = ["Here is our conversation so far:\n"]
    for m in messages[:-1]:
        who = "Student" if m["role"] == "user" else "You (tutor)"
        parts.append(f"{who}: {m['content']}")
    parts.append(f"\nStudent's new message: {messages[-1]['content']}")
    return "\n".join(parts)


def stream_chat(record: dict, messages: list[dict]) -> Iterator[str]:
    """Yield assistant text chunks for a tutor turn."""
    if not _claude_bin():
        yield "[chat unavailable] " + available()[1]
        return
    args = _base_args(_full_system(record), stream=True) + [_render_prompt(messages)]
    try:
        with tempfile.TemporaryDirectory() as cwd:
            proc = subprocess.Popen(
                args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                cwd=cwd, text=True, bufsize=1,
            )
            for line in proc.stdout:
                line = line.strip()
                if not line:
                    continue
                try:
                    e = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if e.get("type") == "stream_event":
                    ev = e.get("event", {})
                    if ev.get("type") == "content_block_delta":
                        d = ev.get("delta", {})
                        if d.get("type") == "text_delta":
                            yield d["text"]
                elif e.get("type") == "result" and e.get("is_error"):
                    yield f"\n[error: {e.get('result') or 'claude returned an error'}]"
            proc.wait()
    except Exception as e:
        yield f"\n[error talking to Claude: {e}]"


# --- artifact drafting -------------------------------------------------------

ARTIFACT_INSTRUCTIONS = {
    "knowledge_gap": (
        "Draft a single flashcard that drills the fact this student didn't know. "
        'Return JSON: {"front": "<a crisp question>", "back": "<the concise fact/answer>"}. '
        "Front should test recall of the concept, not just restate the stem."
    ),
    "logic_priority": (
        "Draft a decision-rule card capturing the NREMT priority/logic principle. "
        'Return JSON: {"situation": "<when this applies>", "principle": "<the if-X-do-Y rule>", '
        '"why": "<one line why>"}. Make it general enough to transfer to other questions.'
    ),
    "misread": (
        "This was a misread, not a knowledge gap, so do NOT make a content flashcard. "
        'Return JSON: {"what_i_misread": "<the exact word/detail missed>", '
        '"the_trap": "<the test-taking pattern to watch for next time>"}.'
    ),
}


def draft_artifact(record: dict, label: str) -> dict:
    """Ask Claude to draft the routed artifact for a label. Returns the parsed
    artifact dict, or {"_error": ...} if unavailable/unparseable."""
    if not _claude_bin():
        return {"_error": available()[1]}
    if label not in ARTIFACT_INSTRUCTIONS:
        return {"_error": f"unknown label: {label}"}
    prompt = (
        ARTIFACT_INSTRUCTIONS[label]
        + "\n\nReturn ONLY the JSON object, no prose.\n\n--- QUESTION ---\n"
        + build_context(record)
    )
    args = _base_args(SYSTEM_PROMPT, stream=False) + [prompt]
    text = ""
    try:
        with tempfile.TemporaryDirectory() as cwd:
            out = subprocess.run(
                args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                cwd=cwd, text=True, timeout=120,
            )
        payload = json.loads(out.stdout)
        if payload.get("is_error"):
            return {"_error": payload.get("result") or "claude returned an error"}
        text = _strip_code_fence((payload.get("result") or "").strip())
        return json.loads(text)
    except json.JSONDecodeError:
        return {"_raw": text, "_error": "Claude did not return valid JSON; shown raw."}
    except Exception as e:
        return {"_error": f"error talking to Claude: {e}"}


def _strip_code_fence(text: str) -> str:
    if text.startswith("```"):
        text = text.split("\n", 1)[-1]
        if text.rstrip().endswith("```"):
            text = text.rstrip()[:-3]
    return text.strip()
