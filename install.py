#!/usr/bin/env python3
"""Install skill-issue's rules and skills for Claude Code, Cursor and Codex.

    python3 install.py                  the rules and the two skills, for every agent found
    python3 install.py motion           those plus the motion skill, for the video engine
    python3 install.py --cursor         only the agents named (--claude, --cursor, --codex)
    python3 install.py --project PATH   link into that repository instead of globally
    python3 install.py --no-rules       leave the session rules out
    python3 install.py --remove         take out everything this clone installed
    python3 install.py --mods           print the CLAUDE_CODE_PLUGIN_DIRS value for the Claude Code mods

Agent config, each kept in a history entry (see scripts/agents_setup.py):

    python3 install.py --settings           add settings/claude.json and the mods to ~/.claude/settings.json
    python3 install.py --layer FILE         with --settings, add a JSON file of your own after it
    python3 install.py --guards             wire guards/ into Claude Code, Codex and Cursor
    python3 install.py --instructions       copy ~/.claude/CLAUDE.md to Codex's AGENTS.md and a Cursor rule
    python3 install.py --retire PATH        first take out every hook, mod and link pointing into PATH
    python3 install.py --history            list what earlier runs replaced
    python3 install.py --diff ID            compare one entry with what is there now
    python3 install.py --rollback ID        put back what that run replaced

Skills are links into this clone, so `git pull` updates them. Running it twice changes
nothing, and a real folder is never replaced.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = Path.home()
CORE = {p.parent.name: p.parent for p in sorted((HERE / "plugin" / "skills").glob("*/SKILL.md"))}
EXTRA = {p.parent.name: p.parent for p in sorted((HERE / "skills").glob("*/SKILL.md"))}
sys.path.insert(0, str(HERE / "scripts"))
# agent: (config folder, skills folder)
AGENTS = {
    "claude": (Path(os.environ.get("CLAUDE_CONFIG_DIR") or HOME / ".claude"), None),
    "cursor": (HOME / ".cursor", None),
    "codex": (Path(os.environ.get("CODEX_HOME") or HOME / ".codex"), HOME / ".agents" / "skills"),
}


def ours(link: Path) -> bool:
    return link.is_symlink() and HERE in (link.parent / os.readlink(link)).resolve().parents


def place(target: Path, source: Path) -> str:
    if target.is_symlink():
        if target.resolve() == source.resolve():
            return f"no change: {target}"
        target.unlink()
    elif target.exists():
        return f"{target} is a real folder or file, left alone. Move it away and run this again."
    target.parent.mkdir(parents=True, exist_ok=True)
    target.symlink_to(source, target_is_directory=source.is_dir())
    return f"linked {target}"


def clear(folder: Path, every: bool) -> None:
    """Take out this clone's links: all of them, or only the ones to a skill it no longer has."""
    if not folder.is_dir():
        return
    for link in sorted(folder.iterdir()):
        if ours(link) and (every or not link.exists()):
            link.unlink()
            print(f"unlinked {link}")


def destinations(chosen: list[str], project: Path | None) -> list[Path]:
    if project:
        return [project / ".claude" / "skills"]
    return [AGENTS[agent][1] or AGENTS[agent][0] / "skills" for agent in chosen]


def mods() -> None:
    # Nothing here writes settings.
    folders = sorted((HERE / "mods").glob("*/.claude-plugin/plugin.json"))
    names = [f.parent.parent for f in folders]
    value = ":".join(str(d) for d in names)
    print("Add this under env in ~/.claude/settings.json. Join other folders to it with a colon.")
    print(json.dumps({"CLAUDE_CODE_PLUGIN_DIRS": value}, indent=2))
    print("Start a new session afterwards.")


def _values(args: list[str], flag: str) -> list[str]:
    found = []
    while flag in args:
        at = args.index(flag)
        if at + 1 == len(args):
            raise SystemExit(f"{flag} needs a value")
        found.append(args.pop(at + 1))
        args.pop(at)
    return found


def main() -> None:
    args = sys.argv[1:]
    if "--mods" in args:
        return mods()
    import agents_setup

    if "--history" in args:
        return agents_setup.history()
    for flag, action in (("--diff", agents_setup.diff), ("--rollback", agents_setup.rollback)):
        if flag in args:
            return action(_values(args, flag)[0])
    with agents_setup.Session("install.py " + " ".join(args)) as session:
        install(args, session, agents_setup)


def install(args: list[str], session, agents_setup) -> None:
    retired = [Path(p).expanduser() for p in _values(args, "--retire")]
    layers = [Path(p).expanduser() for p in _values(args, "--layer")]
    remove = "--remove" in args
    rules = "--no-rules" not in args
    project = None
    if "--project" in args:
        at = args.index("--project")
        if at + 1 == len(args):
            raise SystemExit("--project needs a path")
        project = Path(args.pop(at + 1)).expanduser().resolve()
    named = [a for a in AGENTS if f"--{a}" in args]
    chosen = named or [a for a in AGENTS if AGENTS[a][0].is_dir()]
    if not chosen and not project:
        raise SystemExit("no Claude Code, Cursor or Codex config folder found; name one, for example --claude")
    wanted = dict(CORE)
    for name in (a for a in args if not a.startswith("--")):
        if name not in EXTRA:
            raise SystemExit(f"no skill called {name}; the extra ones are: {', '.join(EXTRA)}")
        wanted[name] = EXTRA[name]
    for old in retired:
        agents_setup.retire(old, session, set(wanted))
    for skills in destinations(chosen, project):
        clear(skills, every=remove)
        if not remove:
            for name, source in wanted.items():
                print(place(skills / name, source))
    if rules and not project:
        flags = [f"--{a}" for a in chosen] + (["--remove"] if remove else [])
        subprocess.run([sys.executable, str(HERE / "plugin" / "rules" / "install.py"), *flags], check=True,
                       env={**os.environ, "STUDIO_HISTORY": "1"})
    if project or remove:
        return
    if "--guards" in args:
        agents_setup.guards(chosen)
    if "--settings" in args:
        agents_setup.settings(layers)
    if "--instructions" in args:
        agents_setup.instructions(chosen)


if __name__ == "__main__":
    main()
