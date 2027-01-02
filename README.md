# skill-issue

14 rules that stop coding agents from making the mistakes they keep making.

## Install

In Claude Code:

```
/plugin marketplace add jeevankarandikar/skill-issue
/plugin install skill-issue@skill-issue
```

Using Cursor, Codex or a work account? See [other ways to install](docs/other-ways-to-install.md).

## The rules

This is the short version. Agents read [the full one](plugin/rules/RULES.md).

**The project decides**

1. Follow the project's own instructions and design first.
2. If people will see it and there's no design file, write one.
3. In a shared project, change only what was asked.
4. Point out anything the project should have written down.

**Habits to drop**

5. Don't repeat yourself or end with a generic offer. Specific suggestions are welcome.
6. Write plain sentences, with no slogans.
7. Don't start every bullet with a bold label.
8. Never make up facts, promises or logos.
9. Write about the subject, never about the page.

**Before handing over work**

10. Test it the way it will be used.
11. Open it and use it like a person would.
12. Read it fresh, then check it against the request.
13. Fix what's wrong and look again.
14. Start with what still fails and what wasn't checked.

## How we came up with them

We gave Claude ordinary work with no rules and noted what went wrong. Then we added rules, took them out one at a time, and kept the ones that helped. A few stay on judgment, because the mistake costs too much. More rules made the work worse, so the list is short.

Most of this was on Opus 5.6, some on Sonnet 5.6, and the tests were small. [See the results and what's untested](docs/how-we-chose-the-rules.md).

## Also here

- Two skills that open only when needed: [learning from your corrections](plugin/skills/learn-from-feedback/SKILL.md), and [picking tools for video, 3D and CAD](plugin/skills/tools-and-checks/SKILL.md).
- A [video engine](video/README.md) that makes short videos from HTML.

[MIT license](LICENSE)
