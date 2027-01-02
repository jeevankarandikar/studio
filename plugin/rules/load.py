#!/usr/bin/env python3
"""SessionStart hook for Claude Code, Cursor and Codex: gives the model RULES.md. It blocks nothing.

Run `load.py --selftest` to check.
"""
import json
import sys
from pathlib import Path


def answer(event, cursor: bool) -> str:
    """what the hook prints. Any other event gets nothing."""
    if not isinstance(event, dict) or str(event.get("hook_event_name")).lower() != "sessionstart":
        return ""
    # Cursor also runs hooks it imports from Claude Code's settings. That copy gives way to Cursor's own.
    if "cursor_version" in event and not cursor:
        return ""
    rules = (Path(__file__).resolve().parent / "RULES.md").read_text(encoding="utf-8").strip()
    return json.dumps({"additional_context": rules}) if cursor else rules


def _selftest() -> None:
    shared = answer({"hook_event_name": "SessionStart"}, False)
    assert "# Habits to drop" in shared and "# Before handing over any work" in shared
    cursor = {"hook_event_name": "sessionStart", "cursor_version": "1"}
    assert json.loads(answer(cursor, True))["additional_context"] == shared
    assert answer(cursor, False) == answer({"hook_event_name": "Stop"}, False) == answer([], False) == ""
    print("selftest ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        _selftest()
    else:
        try:
            given = json.load(sys.stdin)
        except ValueError:
            given = None
        print(answer(given, "--cursor" in sys.argv), end="")
