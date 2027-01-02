# How we chose the rules

The rules are in [RULES.md](../plugin/rules/RULES.md), numbered here in the order they appear there.

We started with about 25 skills and a long list of habits we kept having to correct. Newer models already avoid many of them, so each habit had to show up before it got a rule.

1. **We asked for ordinary work with no rules.** Opus 5.6 and Sonnet 5.6 each made 20 chat replies, 20 drafts and 20 web pages. Em dashes, "not just X, it's Y" and words like "delve" never appeared, so they have no rule.
2. **We tried a rule for every habit that did appear.** The habits nearly stopped, but the pages turned grey and alike, the drafts went flat, and most pages had blanks such as "[Your name]". Too many rules made the work worse.
3. **We cut the list to 13 and took out one rule at a time.** That was 640 more outputs. Two rules clearly earned their place, both on Opus. Four showed no sign of being needed and were cut, though half of one came back later as part of rule 6.
4. **We gave Opus 5.6 whole jobs, with its tools on.** Small test projects had faults planted in them, or other people working on them. Rules 3 and 4, and most of 9 to 14, come from there.
5. **We ran the set on real projects.** It did about as well as an older version with 16 rules and seven skills, at about the same cost, so we kept the smaller one. That was three jobs, run twice for each version.

Taste was left out on purpose. Colors, layout and fonts belong in each project's own `DESIGN.md` or `CLAUDE.md`.

## Why each rule is here

"Opus" is Opus 5.6 and "Sonnet" is Sonnet 5.6. "Without it" means the rule was missing, and the other rules were often still there.

| Rule | What we saw | Tested on |
| --- | --- | --- |
| 1. Project first | Our judgment. In the one test of it, Claude followed the project's own rule with or without ours | Opus |
| 2. Design file | Claude wrote one in 2 of 2 jobs with the rule and 0 of 2 without. The next page looked no better for it, so it is there for later sessions and other people | Opus |
| 3. Shared projects | Claude fixed things nobody asked about in 3 of 3 runs without it, and 0 of 3 with it | Opus |
| 4. One line to add | Claude offered the missing line in 3 of 3 runs with it, and 0 of 3 without | Opus |
| 5. No repeats or offers | Repeats or offers in 10 of 20 replies without it and 5 of 20 with it on Opus. No real change on Sonnet, at 6 and 7. These counts are for an older wording that ruled out every offer | Both |
| 6. Plain sentences | Slogans in 6 of 20 pages without it and none with it on Opus, and 5 of 17 and 2 of 17 on Sonnet. The part about two clauses showed no clear effect alone. It came back because Opus kept doing it | Both |
| 7. No bold labels | Bold labels in 11 of 20 replies without it and none with it on Opus, and 5 and 1 on Sonnet. This is our clearest result | Both |
| 8. Nothing invented | With no rules, invented facts in 19 of 40 drafts and pages on Opus and 18 on Sonnet. With the list of 13, 2 and 3. Taking out this rule alone changed little, but one false claim about a real person can do harm | Both |
| 9. About the subject | A shop page had the heading "What we fix" in 3 of 3 runs without an earlier version of this, and 0 of 6 with it | Opus |
| 10. Check the real form | Our judgment, not tested alone | No |
| 11 to 14. Look, read, fix, report | With an earlier wording, Claude fixed 39 of 39 planted faults, against 35 without. Jobs took about twice as long | Opus |

These parts are newer than every test:

- Rule 5 now allows a specific suggestion, and a reminder of something you missed. The older wording ruled out both, and those can be useful.
- "Don't loosen a check you just failed" and "ask for what you need" come from one real job where Claude did neither.
- "When two fixes for the same fault have failed" is an idea from [pstack](https://github.com/cursor/plugins/tree/main/pstack).

The sentence in rule 13 about projects only one person works on was tested in the older version. We dropped it, saw Claude list old faults without fixing them, and put it back.

## What we don't know

- These are small tests. A gap of two or three can be chance.
- We tested Opus 5.6 and Sonnet 5.6 only. Other models may need different rules.
- Opus 5.6 did much of the scoring, its own work included. We read some of the results to check it, and threw out the checks that failed.
- The list of habits began with one person's dislikes.

When a new model comes out, try a few real jobs without the rules and delete the ones you don't miss.
