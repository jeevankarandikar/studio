#!/usr/bin/env python3
"""Install studio's design skills for Claude Code, Cursor and Codex.

    python3 install.py                  the core set, for every agent found
    python3 install.py --list           show every group
    python3 install.py stageshow        the core set plus that group
    python3 install.py --all            every group
    python3 install.py --cursor         only the agents named (--claude, --cursor, --codex)
    python3 install.py --project PATH   link into that repository instead of globally
    python3 install.py --no-guard       leave the writing guard out
    python3 install.py --remove         take out everything this clone installed
    python3 install.py --check          confirm vendored skills match their pins and licenses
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
MANIFEST = json.loads((HERE / "skills.json").read_text())
SOURCES = {s["group"]: s for s in MANIFEST["sources"]}
CORE = MANIFEST["groups"]["core"]
sys.path.insert(0, str(HERE / "scripts"))
# agent: (config folder, skills folder)
AGENTS = {
    "claude": (Path(os.environ.get("CLAUDE_CONFIG_DIR") or HOME / ".claude"), None),
    "cursor": (HOME / ".cursor", None),
    "codex": (Path(os.environ.get("CODEX_HOME") or HOME / ".codex"), HOME / ".agents" / "skills"),
}


def skill_paths(groups: list[str]) -> dict[str, Path]:
    found = {name: HERE / "skills" / name for name in CORE["skills"]}
    for group in groups:
        found.update({name: HERE / "skills" / name for name in SOURCES[group]["skills"]})
    return found


def ours(link: Path) -> bool:
    return link.is_symlink() and HERE in Path(os.readlink(link)).parents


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


def clear(folder: Path) -> None:
    if not folder.is_dir():
        return
    for link in sorted(folder.iterdir()):
        if ours(link):
            link.unlink()
            print(f"unlinked {link}")


def destinations(chosen: list[str], project: Path | None) -> list[Path]:
    if project:
        return [project / ".claude" / "skills"]
    return [AGENTS[agent][1] or AGENTS[agent][0] / "skills" for agent in chosen]


def show() -> None:
    print(f"core: {CORE['about']}\n  {', '.join(CORE['skills'])}")
    for group, source in SOURCES.items():
        print(f"{group}: {source['about']} ({source['author']}, {source['license']})\n  {', '.join(source['skills'])}")


def check() -> None:
    from vendor import tree_hash

    bad = 0
    for source in MANIFEST["sources"]:
        for name in source["skills"]:
            folder = HERE / "skills" / name
            problems = []
            if tree_hash(folder) != source["hashes"][name]:
                problems.append("differs from its pin")
            for license_file in source["licenses"]:
                if not (folder / Path(license_file).name).is_file():
                    problems.append(f"{Path(license_file).name} missing")
            if not (folder / "UPSTREAM.json").is_file():
                problems.append("UPSTREAM.json missing")
            for pattern in source.get("exclude", []):
                if pattern not in ("LICENSE", "NOTICE.md") and list(folder.glob(pattern)):
                    problems.append(f"{pattern} is present and must not be")
            bad += len(problems)
            print(f"{'FAIL' if problems else 'ok'} {name}{': ' + ', '.join(problems) if problems else ''}")
    raise SystemExit(1 if bad else 0)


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
    if "--list" in args:
        return show()
    if "--check" in args:
        return check()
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
    guard = "--no-guard" not in args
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
    groups = list(SOURCES) if "--all" in args else [a for a in args if not a.startswith("--")]
    for group in groups:
        if group not in SOURCES:
            raise SystemExit(f"no group called {group}; --list shows them")
    for old in retired:
        agents_setup.retire(old, session, set(skill_paths(groups)))
    for skills in destinations(chosen, project):
        if remove:
            clear(skills)
            continue
        for name, source in skill_paths(groups).items():
            print(place(skills / name, source))
    if guard and not project:
        flags = [f"--{a}" for a in chosen] + (["--remove"] if remove else [])
        subprocess.run([sys.executable, str(HERE / "writing-guard" / "install.py"), *flags], check=True,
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
