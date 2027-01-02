#!/usr/bin/env python3
"""install.py against a throwaway home that still has an older install in it.

    python3 scripts/test_install.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
OLD_HOOK = {"type": "command", "command": 'python3 "$HOME/old/writing-guard/writing_guard.py"'}
OWN_HOOK = {"type": "command", "command": "say done"}


def run(home: Path, *args: str, ok: bool = True) -> str:
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CONFIG_DIR", "CODEX_HOME")}
    done = subprocess.run([sys.executable, "-B", str(HERE / "install.py"), *args], env={**env, "HOME": str(home)},
                          capture_output=True, text=True)
    assert (done.returncode == 0) == ok, f"install.py {' '.join(args)}:\n{done.stdout}\n{done.stderr}"
    return done.stdout


def main() -> None:
    home = Path(tempfile.mkdtemp(prefix="skill-issue-test-"))
    try:
        claude, cursor, codex = home / ".claude", home / ".cursor", home / ".codex"
        for folder in (claude / "skills" / "mine", cursor, codex):
            folder.mkdir(parents=True)
        (claude / "skills" / "gone").symlink_to(HERE / "video" / "skills" / "gone")  # a skill this clone no longer has
        (claude / "settings.json").write_text(json.dumps({"model": "opus", "hooks": {"Stop": [{"hooks": [OLD_HOOK, OWN_HOOK]}]}}))

        run(home, "motion")
        for name in ("learn-from-feedback", "tools-and-checks"):
            for skills in (claude / "skills", cursor / "skills", home / ".agents" / "skills"):
                assert (skills / name).resolve() == HERE / "plugin" / "skills" / name
        assert (claude / "skills" / "motion").resolve() == HERE / "video" / "skills" / "motion"
        assert not (claude / "skills" / "gone").is_symlink() and (claude / "skills" / "mine").is_dir()
        settings = json.loads((claude / "settings.json").read_text())
        assert settings["model"] == "opus" and settings["hooks"]["Stop"] == [{"hooks": [OWN_HOOK]}], settings
        for path in (claude / "settings.json", cursor / "hooks.json", codex / "hooks.json"):
            assert path.read_text().count("/rules/load.py") == 1, path

        before = (claude / "settings.json").read_text()
        again = run(home, "motion")
        assert "linked" not in again and (claude / "settings.json").read_text() == before, again

        run(home, "--guards", ok=False)  # an option that is gone must not pass in silence
        run(home, "--project", str(home / "repo"))
        assert (home / "repo" / ".claude" / "skills" / "tools-and-checks").is_symlink()

        run(home, "--remove")
        assert [p.name for p in (claude / "skills").iterdir()] == ["mine"]
        assert "load.py" not in (claude / "settings.json").read_text() and "say done" in (claude / "settings.json").read_text()
    finally:
        shutil.rmtree(home, ignore_errors=True)
    print("install test ok")


if __name__ == "__main__":
    main()
