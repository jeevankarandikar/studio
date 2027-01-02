# Guards and mods

These are optional. Run the commands from your clone of this repository.

## Guards

`guards/` holds two hooks for Claude Code, Codex and Cursor.

- `bash_guard.py` refuses git commands that can't be undone, dropped tables, skipped hooks, and recursive `rm` outside temp and build folders.
- `file_guard.py` refuses files in folders you name.

```bash
python3 install.py --guards
```

Name your folders under `env` in `~/.claude/settings.json`:

```json
"STUDIO_GUARD_BLOCKED": "~/Desktop:~/Downloads",
"STUDIO_GUARD_PROJECTS": "~/Developer/GitHub"
```

Set `STUDIO_GUARD_TRAILERS` to `deny` to refuse commit trailers too.

## Mods

The mods need Claude Code 2.1.287 or later. `python3 install.py --mods` prints the line that loads them in every session.

| Mod | What it does |
| --- | --- |
| [`model-routing`](../mods/model-routing) | Puts a model and effort table in the system prompt, and holds an agent call that names no model |
| [`run-guard`](../mods/run-guard) | Holds a command once when it would spend the wrong API key, touch real data or run for hours in the foreground |

## Settings for every agent

| Flag for `install.py` | What it does |
| --- | --- |
| `--settings` | Adds `settings/claude.json` and the mods to `~/.claude/settings.json`. A key you already set keeps its value |
| `--layer FILE` | With `--settings`, adds a JSON file of your own after it |
| `--instructions` | Copies `~/.claude/CLAUDE.md` to Codex's `AGENTS.md` and a Cursor rule |
| `--retire PATH` | First takes out every hook, mod and link that points into `PATH` |
| `--history`, `--diff ID`, `--rollback ID` | Lists what earlier runs replaced, compares one with what is there now, or puts it back |

Replaced files are kept in `~/.local/state/studio/history`.
