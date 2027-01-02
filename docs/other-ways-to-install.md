# Other ways to install

## Cursor and Codex

Clone the repository and run the installer. It sets up every agent it finds, Claude Code too, so don't use it beside the plugin or the rules load twice.

```bash
git clone https://github.com/jeevankarandikar/skill-issue.git ~/skill-issue
python3 ~/skill-issue/install.py
```

In Codex, type `/hooks` and press `t` to trust the new hook. `git pull` updates it, and `install.py --remove` takes it out.

## If your workplace blocks plugins and hooks

If it allows your own files, copy [RULES.md](../plugin/rules/RULES.md) to `~/.claude/rules/skill-issue.md`.
