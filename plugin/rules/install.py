#!/usr/bin/env python3
"""Have Claude Code, Cursor and Codex read RULES.md at the start of every session.

    python3 install.py            every agent whose config folder exists
    python3 install.py --cursor   only the ones named (--claude, --cursor, --codex)
    python3 install.py --remove   take it out again

It edits the hooks in ~/.claude/settings.json, ~/.cursor/hooks.json and
~/.codex/hooks.json, and leaves every other entry alone. Running it twice
changes nothing, and the hooks of the old writing guard are taken out. The first
change to a file keeps a copy beside it.
"""
import json
import os
import re
import shutil
import sys
from pathlib import Path

LOAD = Path(__file__).resolve().parent / "load.py"
HOME = Path.home()
# agent: (config folder, hooks file, flag for load.py, nested entries, session start event)
AGENTS = {
    "claude": (Path(os.environ.get("CLAUDE_CONFIG_DIR") or HOME / ".claude"), "settings.json", "", True, "SessionStart"),
    "cursor": (HOME / ".cursor", "hooks.json", " --cursor", False, "sessionStart"),
    "codex": (Path(os.environ.get("CODEX_HOME") or HOME / ".codex"), "hooks.json", " --codex", True, "SessionStart"),
}


def ours(hook) -> bool:
    return isinstance(hook, dict) and bool(re.search(r"writing_guard\.py|/rules/load\.py", str(hook.get("command", ""))))


def without(entry):
    """the entry with our hooks taken out, or None when nothing else is left in it."""
    if not isinstance(entry, dict) or not isinstance(entry.get("hooks"), list):
        return None if ours(entry) else entry
    kept = [h for h in entry["hooks"] if not ours(h)]
    return {**entry, "hooks": kept} if kept or not entry["hooks"] else None


def wire(agent: str, remove: bool) -> str:
    root, filename, flag, nested, start = AGENTS[agent]
    path = root / filename
    try:
        data = json.loads(path.read_text()) if path.exists() else {}
    except ValueError as error:
        return f"{path} is not valid JSON, left alone: {error}"
    if not isinstance(data, dict) or not isinstance(data.get("hooks", {}), dict):
        return f"{path} has an unexpected shape, left alone"
    before = json.dumps(data, sort_keys=True)
    hooks = data.setdefault("hooks", {})
    if any(not isinstance(entries, list) for entries in hooks.values()):
        return f"{path}: a hooks entry is not a list, left alone"
    hook = {"command": f'python3 "{LOAD}"{flag}', "timeout": 10}
    entry = {"hooks": [{"type": "command", **hook}]} if nested else hook
    for event in {**hooks, start: None}:
        wanted = [entry] if event == start and not remove else []
        current = hooks.get(event, [])
        if [e for e in current if without(e) != e] == wanted:
            continue  # already there as written; moving it would rewrite the file for nothing
        entries = [e for e in map(without, current) if e is not None] + wanted
        if entries:
            hooks[event] = entries
        else:
            hooks.pop(event, None)
    if not hooks:
        data.pop("hooks")
    elif agent == "cursor":
        data.setdefault("version", 1)
    if json.dumps(data, sort_keys=True) == before:
        return f"no change: {path}"
    root.mkdir(parents=True, exist_ok=True)
    backup = path.with_name(f"{filename}.before-skill-issue")
    # skill-issue's install.py keeps its own history of every file it changes
    if path.exists() and not backup.exists() and not os.environ.get("STUDIO_HISTORY"):
        shutil.copy2(path, backup)
    temp = path.with_name(f".{filename}.tmp")
    temp.write_text(json.dumps(data, indent=2) + "\n")
    temp.replace(path)
    return f"{'removed from' if remove else 'installed in'} {path}"


def main() -> None:
    named = [a for a in AGENTS if f"--{a}" in sys.argv]
    chosen = named or [a for a in AGENTS if AGENTS[a][0].is_dir()]
    if not chosen:
        raise SystemExit("no Claude Code, Cursor or Codex config folder found; name one, for example --claude")
    for agent in chosen:
        print(f"{agent}: {wire(agent, '--remove' in sys.argv)}")
    print("Start a new session in each agent.")
    if "codex" in chosen and "--remove" not in sys.argv:
        print("Codex skips new hooks until you trust them: open codex, type /hooks, press t.")


if __name__ == "__main__":
    main()
