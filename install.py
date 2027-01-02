#!/usr/bin/env python3
"""Install skill-issue's rules and skills for Claude Code, Cursor and Codex.

    python3 install.py                  the rules and the two skills, for every agent found
    python3 install.py motion           those plus the motion skill, for the video engine
    python3 install.py --cursor         only the agents named (--claude, --cursor, --codex)
    python3 install.py --project PATH   link into that repository instead of globally
    python3 install.py --no-rules       leave the session rules out
    python3 install.py --remove         take out everything this clone installed

Skills are links into this clone, so `git pull` updates them. Running it twice changes
nothing, and a real folder is never replaced.
"""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = Path.home()
CORE = {p.parent.name: p.parent for p in sorted((HERE / "plugin" / "skills").glob("*/SKILL.md"))}
EXTRA = {p.parent.name: p.parent for p in sorted((HERE / "video" / "skills").glob("*/SKILL.md"))}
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


def main() -> None:
    args = sys.argv[1:]
    remove = "--remove" in args
    project = None
    if "--project" in args:
        at = args.index("--project")
        if at + 1 == len(args):
            raise SystemExit("--project needs a path")
        project = Path(args.pop(at + 1)).expanduser().resolve()
        args.remove("--project")
    known = {"--remove", "--no-rules", *(f"--{a}" for a in AGENTS)}
    unknown = [a for a in args if a.startswith("-") and a not in known]
    if unknown:
        raise SystemExit(f"no option called {unknown[0]}; see the top of install.py")
    named = [a for a in AGENTS if f"--{a}" in args]
    chosen = named or [a for a in AGENTS if AGENTS[a][0].is_dir()]
    if not chosen and not project:
        raise SystemExit("no Claude Code, Cursor or Codex config folder found; name one, for example --claude")
    wanted = dict(CORE)
    for name in (a for a in args if not a.startswith("-")):
        if name not in EXTRA:
            raise SystemExit(f"no skill called {name}; the extra ones are: {', '.join(EXTRA)}")
        wanted[name] = EXTRA[name]
    for skills in destinations(chosen, project):
        clear(skills, every=remove)
        if not remove:
            for name, source in wanted.items():
                print(place(skills / name, source))
    if "--no-rules" not in args and not project:
        flags = [f"--{a}" for a in chosen] + (["--remove"] if remove else [])
        subprocess.run([sys.executable, str(HERE / "plugin" / "rules" / "install.py"), *flags], check=True)


if __name__ == "__main__":
    main()
