# studio

Design skills, a writing guard and a video engine for coding agents. It works in Claude Code, Cursor and Codex.

## Install

```bash
git clone https://github.com/jeevankarandikar/studio.git ~/studio
```

```bash
python3 ~/studio/install.py
```

That gives you `design-jeev`, `motion`, `voice`, `sprint-board` and the writing guard in every agent it finds. Stageshow is another author's skill, so it is added by name:

```bash
python3 ~/studio/install.py stageshow
```

Start a new session afterwards. `git pull` updates everything, `install.py --remove` takes it out, and `install.py --project .` links skills into one repository instead of every session.

Codex skips a new hook until you trust it. Open Codex, type `/hooks`, and press `t`. Rendering video also needs the engine set up, which [docs/video.md](docs/video.md) covers.

## Which one to use

| To do this | Use |
| --- | --- |
| Design, build or review an interface in any stack | [`design-jeev`](skills/design-jeev) |
| Make a short motion video for a product | [`motion`](skills/motion) |
| Refuse machine-sounding prose as it is written | [`writing-guard`](writing-guard) |
| Write as yourself, from your own messages in a Samskara archive | [`voice`](skills/voice) |
| Run several agents like a sprint, with one board of priorities, seats, checks and decisions | [`sprint-board`](skills/sprint-board) |
| Draw a product hero, demo or bento tile | [`stageshow`](skills/stageshow) |
| Run a whole site through Stageshow's playground and film gate at every width | [`stageshow_pass.py`](docs/stageshow-pass.md) |

## Mods

Two Claude Code mods sit in `mods/`. They need Claude Code 2.1.287 or later, and `python3 install.py --mods` prints the line that loads them in every session.

| To do this | Use |
| --- | --- |
| Put a model and effort table in the system prompt and hold an agent call that names no model | [`model-routing`](mods/model-routing) |
| Hold a command once when it would spend the wrong API key, touch real data or run for hours in the foreground | [`run-guard`](mods/run-guard) |

## Guards and agent config

`guards/` holds two hooks for Claude Code, Codex and Cursor. `bash_guard.py` refuses irreversible git, dropped tables, skipped hooks and recursive `rm` outside temp and build folders. `file_guard.py` refuses files in folders you name. Both read their folders from your settings, so they hold no one's layout:

```json
"STUDIO_GUARD_BLOCKED": "~/Desktop:~/Downloads",
"STUDIO_GUARD_PROJECTS": "~/Developer/GitHub"
```

`STUDIO_GUARD_TRAILERS` set to `deny` also refuses commit trailers.

`install.py` writes agent config too, and keeps what it replaces:

```bash
python3 install.py --guards --settings --instructions
```

`--guards` wires the two guards into every agent. `--settings` adds `settings/claude.json` and the mods to `~/.claude/settings.json`, and `--layer FILE` adds a JSON file of your own after it; a key you already set keeps its value. `--instructions` copies `~/.claude/CLAUDE.md` to Codex's `AGENTS.md` and a Cursor rule. A `VOICE_CONTEXT` value in your settings is also written to `~/.config/studio/voice-context`, so the voice skill finds your files in Codex and Cursor too. `--retire PATH` first takes out every hook, mod folder and link that points into `PATH`, which can be an old kit or one part studio no longer has.

Every run that changes a file keeps the old version under `~/.local/state/studio/history`. `install.py --history` lists them, `--diff ID` compares one with what is there now, and `--rollback ID` puts it back.

## Where things are

- `skills/` holds one folder per skill.
- `writing-guard/` holds the hook and its rules.
- `guards/` holds the Bash and file guards; `settings/` holds the shared Claude Code settings.
- `studio/`, `kit/` and `templates/` are the video engine, documented in [docs/video.md](docs/video.md).
- `projects/` holds films made with it.
- `mods/` holds the Claude Code mods, each with its tests.
- `skills.json` and `scripts/vendor.py` pin Stageshow to a commit and update it.
- `scripts/check.py` runs studio's checks, the skill linter among them; `--mods` adds each mod's tests.
- `scripts/stageshow_pass.py` serves a site, links it into Stageshow's playground and runs the film gate.

## History

Studio began on 28 May 2026 as skill-issue, eight general skills for Claude Code. The design skill, the motion skill and the writing guard grew there until 2 November, when they moved here, and the October video engine work joined them. Both earlier lines are in this repository's log, so `git log` shows the work from the first commit.

On 30 December 2026 it was cut down, because current models do well without most of the taste and advice skills. What was removed is in the log at commit `13b7f39`.

## Credit

Everything here except Stageshow is MIT, under [LICENSE](LICENSE). Stageshow is by Benji Taylor and keeps its own license in its folder, beside an `UPSTREAM.json` naming the source commit. [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) has the details.
