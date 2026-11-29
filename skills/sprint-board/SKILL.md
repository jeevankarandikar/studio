---
name: sprint-board
description: >-
  Run work shared by two or more agents or sessions like a sprint: one board with P0 to P3,
  a seat and model per agent, what runs in parallel and what waits, a triage-later list, a
  check behind every done, and the decisions the person may hold or revert. Use before
  starting a workflow, a fan-out or an overnight run, and when joining one that has a board.
user-invocable: true
argument-hint: "[folder of the board]"
---

# Sprint board

One folder per run holds the board. `board.json` is the record, and `BOARD.md` is written from it after every command, so people and agents read `BOARD.md` and change it only through `board.py` in this skill's folder. Put the folder where the project keeps untracked notes; a board can hold private evidence, so it is never committed.

`python3 <this skill's folder>/board.py --help` lists the commands, and the top of the file shows each one's flags.

## Priorities

| Priority | Means |
|---|---|
| P0 | Data lost, something private shown, or the person cannot continue |
| P1 | A main flow gives a wrong or missing result |
| P2 | Confusing, inconsistent or visibly broken |
| P3 | Polish |

## Seats

Every agent has a seat with one job, and its model is chosen before it starts. A mistake's cost decides more than the task's length.

| Seat | Model tier | Effort |
|---|---|---|
| Sorts, counts or reformats, with a rule that catches a mistake | smallest | low |
| Walks, finds or makes a small fix to a clear spec | middle | medium |
| Verifies what another seat filed | middle, and another vendor when one is at hand | medium |
| Leads, triages, merges, edits across files | large | medium, high for hard code |
| Open-ended design or an audit where a mistake is hard to see | largest | high |

## Steps for the lead

1. Start the board: `board.py DIR init --goal "<what the run is for>" --limits "<what no seat may do>"`. Check: `BOARD.md` exists and its goal is the person's ask.
2. Add a seat per agent with `seat`, its model and why that model. Check: no seat has two jobs, and `board.py DIR check` names no seat.
3. Put what is already known on the board before anyone walks: an ask from the person is `--kind task` and needs no verdict. Check: the known items are on the board, so no seat files them again.
4. Give every agent the board's folder and its seat name. An agent that cannot run commands returns findings as JSON, and you bring them in with `import`. Check: each agent's prompt names both.
5. Send each P0 to P2 issue to a seat that did not file it, which tries to refute it: `verify`. Check: `board.py DIR check` names no issue that only its finder has seen.
6. Triage every item: `sprint` for confirmed P0 and P1, `next` for confirmed P2, `later` for P3 and anything that needs the person. A sprint item names its size, its files and, with `--after`, what it must follow. Check: nothing is left as filed unless it is in Triage Later on purpose.
7. Let seats claim from Can Start Now. The board refuses a claim that waits for another item or touches a file another seat is in. Check: every item in Running has one seat.
8. Write each call you made for the person with `decide`, including how to revert it. Check: a change to behavior, words or scope has a row.
9. Close with `board.py DIR close`, and report from `BOARD.md`: done with checks, left, decisions, not checked. Check: the command printed `closed`.

## A seat's work

Read `BOARD.md` first. File what you find with `file`, one concrete thing per item, with where it is and what you saw. Claim before you edit, and stay inside the files the item names; if it needs another file, `release` it and say why, so the lead can triage it again. `done` takes the check you ran and its last line as printed. What you could not look at goes in `unchecked`, and what another seat should know goes in `note`.

## Recovery

| What happened | Do this |
|---|---|
| A claim is refused | Take another item from Can Start Now, or stop and tell the lead. Never edit the files anyway. |
| A seat ended with an item claimed | The lead reads its diff, then runs `release` as that seat and gives the item to another. |
| The check is red | Leave the item claimed and fix it, or `release` it with the red line in the reason. |
| Two seats filed the same thing in different words | Triage one to `refuted` with the other's id as the reason. |
| Something urgent arrives mid-run | File it, verify it, triage it into the sprint; running items finish first unless it is a P0 in their files. |
| The person holds a decision | Revert it as its row says and add a `note` on the item. |
| `board.json` was edited by hand | Run `board.py DIR check` and fix what it names through the commands. |
