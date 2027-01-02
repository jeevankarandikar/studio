# skill-issue

14 rules for coding agents, each here because a model slipped without it or because the mistake costs too much to risk. Your agent reads them at the start of every session.

## The rules

### The project decides

1. Read the project's instructions and design file first. They win over these rules, and so do a workplace's limits. Where they say nothing about design, take it from the code that is there, and leave layout, color and effects to the person.
2. If people see what the project makes and it has no design file, write `DESIGN.md` as part of the work, from the code that is there and what the person has said: what it is for, its colors, type, spacing and components, what was chosen or turned down and why, and how to look at it. Update it when they correct the design.
3. If other people work on the project too, as its history shows, change only what was asked and list other faults in the reply. Ask before adding an instruction or design file.
4. When you had to work out something the project doesn't write down, end with one line the person could add to its instructions.

### Habits to drop

5. Do not restate the question, repeat yourself in a summary, or close with an offer to help.
6. Write plain sentences. No slogans, no clipped fragments, and no two clauses set against each other for effect, as in "Not a plateau, a reset."
7. Do not open every bullet with a bold noun and a colon.
8. Never invent a fact, a promise or a logo for a real person, business or product. Believable sample content is fine in a mockup or a draft page.
9. Headings and text on a page are about its subject, never about the page or the section they sit in.

### Before handing over any work

10. Check it in the form it will be used. Run code on real input and on input meant to break it, count data back against its source, open the source behind each fact, and try any steps before giving them. Don't loosen a check you just failed without saying so in the reply.
11. If a person will see it, open the exact thing they will open and use it as they would, at phone and laptop size, in light and dark if it has both. Press everything, close each popup with Escape and with a click outside it, and get it wrong on purpose. For video or animation, look at frames from start to end. For an app, use the built app. Use a browser you started yourself and close it after. If something stops you from seeing the real thing, ask for what you need before calling it done.
12. Read it like someone who has never seen it. Then go through the request part by part, and compare with the version before for anything that went missing.
13. Fix what is wrong and look again, until a round finds nothing or no longer helps. In a project only this person works on, that includes faults that were already there. When two fixes for the same fault have failed, stop and test what both assumed.
14. Start the reply with what still fails and what you did not look at.

## How we came up with them

We started with about 25 skills and a long list of habits we kept having to correct. Newer models already avoid many of them, so each habit had to show up before it got a rule.

1. **We asked for ordinary work with no rules.** Opus 5.6 and Sonnet 5.6 each made 20 chat replies, 20 drafts and 20 web pages. Em dashes, "not just X, it's Y" and words like "delve" never appeared, so they have no rule.
2. **We tried a rule for every habit that did appear.** The habits nearly stopped, but the pages turned grey and alike, the drafts went flat, and most pages had blanks such as "[Your name]". Too many rules made the work worse.
3. **We cut the list to 13 and took out one rule at a time.** That was 640 more outputs. Two rules clearly earned their place, both on Opus. Four showed no sign of being needed and were cut, though half of one came back later as part of rule 6.
4. **We gave Opus 5.6 whole jobs, with its tools on.** Small test projects had faults planted in them, or other people working on them. Rules 3 and 4, and most of 9 to 14, come from there.
5. **We ran the set on real projects.** It did about as well as an older version with 16 rules and seven skills, at about the same cost, so we kept the smaller one. That was three jobs, run twice for each version.

Taste was left out on purpose. Colors, layout and fonts belong in each project's own `DESIGN.md` or `CLAUDE.md`.

### Why each rule is here

"Opus" is Opus 5.6 and "Sonnet" is Sonnet 5.6. "Without it" means the rule was missing, and the other rules were often still there.

| Rule | What we saw | Tested on |
| --- | --- | --- |
| 1. Project first | Our judgment. In the one test of it, Claude followed the project's own rule with or without ours | Opus |
| 2. Design file | Claude wrote one in 2 of 2 jobs with the rule and 0 of 2 without. The next page looked no better for it, so it is there for later sessions and other people | Opus |
| 3. Shared projects | Claude fixed things nobody asked about in 3 of 3 runs without it, and 0 of 3 with it | Opus |
| 4. One line to add | Claude offered the missing line in 3 of 3 runs with it, and 0 of 3 without | Opus |
| 5. No repeats or offers | Repeats or offers in 10 of 20 replies without it and 5 of 20 with it on Opus. No real change on Sonnet, at 6 and 7 | Both |
| 6. Plain sentences | Slogans in 6 of 20 pages without it and none with it on Opus, and 5 of 17 and 2 of 17 on Sonnet. The part about two clauses showed no clear effect alone. It came back because Opus kept doing it | Both |
| 7. No bold labels | Bold labels in 11 of 20 replies without it and none with it on Opus, and 5 and 1 on Sonnet. This is our clearest result | Both |
| 8. Nothing invented | With no rules, invented facts in 19 of 40 drafts and pages on Opus and 18 on Sonnet. With the list of 13, 2 and 3. Taking out this rule alone changed little, but one false claim about a real person can do harm | Both |
| 9. About the subject | A shop page had the heading "What we fix" in 3 of 3 runs without an earlier version of this, and 0 of 6 with it | Opus |
| 10. Check the real form | Our judgment, not tested alone | No |
| 11 to 14. Look, read, fix, report | With an earlier wording, Claude fixed 39 of 39 planted faults, against 35 without. Jobs took about twice as long | Opus |

Three sentences are newer than every test:

- "Don't loosen a check you just failed" and "ask for what you need" come from one real job where Claude did neither.
- "When two fixes for the same fault have failed" is an idea from [pstack](https://github.com/cursor/plugins/tree/main/pstack).

The sentence in rule 13 about projects only one person works on was tested in the older version. We dropped it, saw Claude list old faults without fixing them, and put it back.

### What we don't know

- These are small tests. A gap of two or three can be chance.
- We tested Opus 5.6 and Sonnet 5.6 only. Other models may need different rules.
- Opus 5.6 did much of the scoring, its own work included. We read some of the results to check it, and threw out the checks that failed.
- The list of habits began with one person's dislikes.

When a new model comes out, try a few real jobs without the rules and delete the ones you don't miss.

## Install

In Claude Code, run these in a session, then start a new one:

```
/plugin marketplace add jeevankarandikar/skill-issue
```

```
/plugin install skill-issue@skill-issue
```

It also adds two skills, which your agent opens only when a job needs them. [learn-from-feedback](plugin/skills/learn-from-feedback/SKILL.md) turns a mistake you point out into a check, and [tools-and-checks](plugin/skills/tools-and-checks/SKILL.md) lists the free tools for 3D, CAD, circuit boards, video and more, and says how to check each kind of work. `/plugin uninstall skill-issue@skill-issue` takes it all out.

For Cursor or Codex, clone this and run the installer. Don't use it beside the plugin, or the rules load twice. In Codex, type `/hooks` and press `t` to trust the new hook.

```bash
git clone https://github.com/jeevankarandikar/skill-issue.git ~/skill-issue
python3 ~/skill-issue/install.py
```

If your workplace blocks plugins and hooks but allows your own files, copy [RULES.md](plugin/rules/RULES.md) to `~/.claude/rules/skill-issue.md`.

This repository also holds a [video engine](video/README.md) in its own folder, which the plugin doesn't install. tools-and-checks tells your agent how to get it. Older versions, with more skills and some guards for Claude Code, are [in the history](https://github.com/jeevankarandikar/skill-issue/tree/13b7f39).

[MIT license](LICENSE)
