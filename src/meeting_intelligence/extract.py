"""Extract decisions and action items from a transcript.

Pattern-based extraction over speaker turns. In production this layer
is usually an LLM with a structured-output schema; the interface here
(transcript in, decisions + action items out) is the same, and the
evaluation harness judges either implementation.

Design choice: extract from speaker turns, not raw text, so owners
and assigners stay attached to what was said.
"""
from __future__ import annotations

import re

from .data import DUE, SPEAKERS

_DECISION_PATTERNS = [
    re.compile(r"[Ww]e have decided to (.+?)\."),
    re.compile(r"[Dd]ecision: we will (.+?)\."),
    re.compile(r"we agree to (.+?)\."),
]
_ACTION_PATTERNS = [
    re.compile(r"(\w+), can you (.+?) by (.+?)\?"),
    re.compile(r"[Aa]ction item: (\w+) will (.+?) by (.+?)\."),
    re.compile(r"(\w+) to (.+?) by (.+?), please\."),
]


def extract(transcript: str) -> dict:
    decisions: list[str] = []
    action_items: list[dict] = []
    for line in transcript.splitlines():
        text = line.split(": ", 1)[-1] if ": " in line else line
        for pattern in _DECISION_PATTERNS:
            m = pattern.search(text)
            if m:
                decisions.append(m.group(1).strip())
        for pattern in _ACTION_PATTERNS:
            m = pattern.search(text)
            if m and m.group(1) in SPEAKERS:
                due = m.group(3).strip()
                # Keep the due phrase only if it looks like a known form;
                # ASR noise can mangle it, and a wrong date is worse
                # than a missing one.
                action_items.append({
                    "owner": m.group(1),
                    "task": m.group(2).strip(),
                    "due": due if due in DUE else None,
                })
    return {"decisions": decisions, "action_items": action_items}


def summarize(meeting_id: str, extracted: dict) -> str:
    lines = [f"Meeting summary — {meeting_id}", "", "Decisions:"]
    lines += [f"- {d}" for d in extracted["decisions"]] or ["- (none recorded)"]
    lines += ["", "Action items:"]
    for item in extracted["action_items"]:
        due = f" (due {item['due']})" if item["due"] else ""
        lines.append(f"- {item['owner']}: {item['task']}{due}")
    if not extracted["action_items"]:
        lines.append("- (none recorded)")
    return "\n".join(lines)
