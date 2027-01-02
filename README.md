# skill-issue

A small set of rules that gets a coding agent to check its own work, follow each project's design and stop writing like a chatbot. It works in Claude Code, Cursor and Codex.

## Install

In Claude Code, run these in a session, then start a new one:

```
/plugin marketplace add jeevankarandikar/skill-issue
```

```
/plugin install skill-issue@skill-issue
```

To take it out, run `/plugin uninstall skill-issue@skill-issue`.

For Cursor or Codex, clone it and run the installer. It sets up every agent it finds, Claude Code too, so don't use it beside the plugin or the rules load twice.

```bash
git clone https://github.com/jeevankarandikar/skill-issue.git ~/skill-issue
python3 ~/skill-issue/install.py
```

`git pull` updates it, and `install.py --remove` takes it out. Codex ignores a new hook until you trust it: type `/hooks` in Codex and press `t`.

On a work account, your admin may block plugins or hooks. The skills still work without hooks, but the rules don't load. If your workplace allows it, copy [RULES.md](plugin/rules/RULES.md) to `~/.claude/rules/skill-issue.md` instead.

## What you get

| Part | What it does |
| --- | --- |
| [The rules](plugin/rules/RULES.md) | 14 lines every session reads. Follow the project first, drop the habits models fall into, and check work before handing it over |
| [learn-from-feedback](plugin/skills/learn-from-feedback/SKILL.md) | A skill for when you point out a mistake. It fixes the mistake everywhere, then adds a check so it doesn't come back |
| [tools-and-checks](plugin/skills/tools-and-checks/SKILL.md) | A skill that picks a free tool for 3D, CAD, video and other jobs, and says how to check each kind of work |

There is nothing to fill in. The rules hold no one's taste, because that belongs in each project's own `DESIGN.md` or `CLAUDE.md`, which wins over them. If a project people will see has no design file, Claude writes one. In a project you share with others, it asks first.

## Also in this repository

These are separate, and the plugin doesn't install them.

- The video engine renders short motion videos from HTML. Read [docs/video.md](docs/video.md), and add its skill with `python3 install.py motion`. Its command is still called `studio`.
- The guards stop an agent from running commands that can't be undone, or writing in folders you name. The mods for Claude Code choose models and hold risky commands. Both are in [docs/guards-and-mods.md](docs/guards-and-mods.md).

## Change it

Edit `plugin/`, then run `python3 scripts/check.py`. Add `--mods` to test the mods too.

Older versions had more design and writing skills. They are in the history at commit [`13b7f39`](https://github.com/jeevankarandikar/skill-issue/tree/13b7f39).

[MIT license](LICENSE)
