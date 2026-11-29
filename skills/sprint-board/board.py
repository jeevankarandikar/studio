#!/usr/bin/env python3
"""One board for a run of several agents: who is on it, what was filed, what runs when, what was decided.

    python3 board.py DIR init --goal TEXT [--limits TEXT]
    python3 board.py DIR seat NAME --model MODEL --why TEXT --job TEXT
    python3 board.py DIR file --by SEAT --title T --priority P0..P3 --where W --evidence E [--kind issue|task] [--fix F]
    python3 board.py DIR import FILE [--by SEAT]      a JSON list of findings, {"issues": [...]}, or a list of those by seat
    python3 board.py DIR verify ID --by SEAT --verdict confirmed|refuted --evidence E
    python3 board.py DIR triage ID --to sprint|next|later|refuted --why W [--priority P] [--size S|M|L] [--files a,b] [--after ID,ID]
    python3 board.py DIR claim ID --by SEAT
    python3 board.py DIR release ID --by SEAT --why W
    python3 board.py DIR done ID --by SEAT --check COMMAND --result LAST_LINE [--commit HASH]
    python3 board.py DIR note ID --by SEAT --text T
    python3 board.py DIR decide --what W --why W --revert HOW [--by SEAT]
    python3 board.py DIR unchecked --by SEAT --text T
    python3 board.py DIR close --by SEAT              prints what is left; fails while work is claimed
    python3 board.py DIR check                        the board's own rules, exit 1 on a break
    python3 board.py --selftest

DIR/board.json is the record and DIR/BOARD.md is written from it after every command,
so agents read BOARD.md and change it only through this script.
"""
import argparse
import contextlib
import json
import os
import sys
import tempfile
import time
from pathlib import Path

try:
    import fcntl
except ImportError:
    fcntl = None

PRIORITIES = ("P0", "P1", "P2", "P3")
PLACES = ("filed", "sprint", "next", "later", "refuted")
EMPTY = {"goal": "", "limits": "", "opened": "", "closed": "", "seats": {}, "items": [], "decisions": [], "unchecked": []}


class Refused(Exception):
    """The board's rules say no; the sentence says what to do instead."""


def now() -> str:
    return time.strftime("%Y-%m-%d %H:%M %Z")


def load(folder: Path) -> dict:
    path = folder / "board.json"
    if not path.is_file():
        raise Refused(f"no board in {folder}; start one with init")
    return json.loads(path.read_text(encoding="utf-8"))


def save(folder: Path, board: dict) -> None:
    for name, text in (("board.json", json.dumps(board, indent=1) + "\n"), ("BOARD.md", render(board))):
        temp = folder / f".{name}.{os.getpid()}"
        temp.write_text(text, encoding="utf-8")
        os.replace(temp, folder / name)


@contextlib.contextmanager
def held(folder: Path):
    """One writer at a time, so two seats cannot claim the same item."""
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / ".board.lock", "w") as lock:
        if fcntl:
            fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def split(text: str) -> list[str]:
    return [p.strip() for p in (text or "").split(",") if p.strip()]


def item(board: dict, ident: str) -> dict:
    for found in board["items"]:
        if found["id"] == ident:
            return found
    raise Refused(f"no item {ident} on this board")


def need_seat(board: dict, name: str) -> None:
    if name not in board["seats"]:
        raise Refused(f"{name} has no seat; add it with seat {name} --model ... --why ... --job ...")


def overlaps(a: list[str], b: list[str]) -> list[str]:
    """Files or folders two items both touch; a folder holds everything under it."""
    shared = []
    for left in a:
        for right in b:
            x, y = left.rstrip("/"), right.rstrip("/")
            if x == y or x.startswith(y + "/") or y.startswith(x + "/"):
                shared.append(left if len(x) >= len(y) else right)
    return sorted(set(shared))


def blocked_by(board: dict, it: dict) -> str:
    """Why this item cannot start now, or an empty string."""
    for ident in it["after"]:
        other = item(board, ident)
        if other["state"] != "done" and other["place"] != "refuted":
            return f"waits for {ident}"
    for other in board["items"]:
        if other is not it and other["state"] == "doing":
            shared = overlaps(it["files"], other["files"])
            if shared:
                return f"{other['id']} is in {', '.join(shared)}"
    return ""


def cycle(board: dict) -> list[str]:
    after = {i["id"]: i["after"] for i in board["items"]}

    def walk(ident: str, path: list[str]) -> list[str]:
        if ident in path:
            return path[path.index(ident):] + [ident]
        for nxt in after.get(ident, []):
            found = walk(nxt, path + [ident])
            if found:
                return found
        return []
    for ident in after:
        found = walk(ident, [])
        if found:
            return found
    return []


def add(board: dict, by: str, title: str, priority: str, where: str, evidence: str, kind: str = "issue", fix: str = "") -> dict:
    need_seat(board, by)
    if priority not in PRIORITIES:
        raise Refused(f"priority is one of {', '.join(PRIORITIES)}, not {priority!r}")
    for label, value in (("title", title), ("where", where), ("evidence", evidence)):
        if not str(value).strip():
            raise Refused(f"an item needs its {label}")
    new = {"id": f"W-{len(board['items']) + 1:03d}", "title": title.strip(), "kind": kind, "priority": priority,
           "where": where.strip(), "evidence": evidence.strip(), "fix": fix.strip(), "by": by, "also": [],
           "verdict": "", "verifier": "", "verified_how": "", "place": "filed", "why": "", "size": "",
           "files": [], "after": [], "state": "open", "owner": "", "check": "", "result": "", "commit": "", "notes": []}
    for old in board["items"]:
        if old["title"].lower() == new["title"].lower() and old["where"].lower() == new["where"].lower():
            if by not in [old["by"], *old["also"]]:
                old["also"].append(by)
            return old
    board["items"].append(new)
    return new


def bring_in(board: dict, data, by: str) -> int:
    rows = data.get("issues", data.get("items")) if isinstance(data, dict) else data
    if not isinstance(rows, list):
        raise Refused("the file holds no list of findings")
    flat = []
    for row in rows:
        inner = row.get("issues")
        flat += [{"persona": row.get("persona") or row.get("seat"), **r} for r in inner] if isinstance(inner, list) else [row]
    count = 0
    for row in flat:
        seat = by or row.get("seat") or row.get("persona") or row.get("by") or ""
        if isinstance(seat, list):
            seat = seat[0] if seat else ""
        evidence = row.get("evidence") or ". ".join(str(row[k]) for k in ("steps", "saw", "expected") if row.get(k))
        priority = row.get("priority") or row.get("severity") or "P3"
        new = add(board, seat, row.get("title", ""), priority, row.get("where", ""), evidence or "none given",
                  row.get("board_kind", "issue"), row.get("fix", ""))
        said = str(row.get("verified", row.get("verdict", ""))).lower()
        if said in ("confirmed", "refuted") and not new["verdict"]:
            new["verdict"], new["verifier"] = said, row.get("verified_by", "import")
            new["verified_how"] = row.get("verifier", "") or row.get("why", "")
            if said == "refuted":
                new["place"] = "refuted"
        count += 1
    return count


def verify(board: dict, ident: str, by: str, verdict: str, evidence: str) -> dict:
    it = item(board, ident)
    need_seat(board, by)
    if by == it["by"] or by in it["also"]:
        raise Refused(f"{by} filed {ident}; another seat verifies it")
    it.update(verdict=verdict, verifier=by, verified_how=evidence)
    if verdict == "refuted":
        it.update(place="refuted", state="open", owner="")
    return it


def triage(board: dict, ident: str, to: str, why: str, priority: str, size: str, files: list[str], after: list[str]) -> dict:
    it = item(board, ident)
    if it["state"] == "doing":
        raise Refused(f"{it['owner']} is working on {ident}; release it first")
    if to == "sprint":
        if it["kind"] == "issue" and it["verdict"] != "confirmed":
            raise Refused(f"{ident} is not confirmed by a second seat; verify it or send it to later")
        if not (size or it["size"]):
            raise Refused("a sprint item needs --size S, M or L")
        if not (files or it["files"]):
            raise Refused("a sprint item names the files it will touch, so the board can tell parallel from series")
    for other in after:
        item(board, other)
    old_after = it["after"]
    it["after"] = after or it["after"]
    loop = cycle(board)
    if loop:
        it["after"] = old_after
        raise Refused(f"that order is a loop: {' after '.join(loop)}")
    it.update(place=to, why=why, priority=priority or it["priority"], size=size or it["size"], files=files or it["files"])
    return it


def claim(board: dict, ident: str, by: str) -> dict:
    it = item(board, ident)
    need_seat(board, by)
    if it["place"] != "sprint":
        raise Refused(f"{ident} is in {it['place']}, and only sprint items are claimed")
    if it["state"] != "open":
        raise Refused(f"{ident} is {it['state']} by {it['owner']}")
    reason = blocked_by(board, it)
    if reason:
        raise Refused(f"{ident} runs in series: {reason}")
    it.update(state="doing", owner=by)
    return it


def finish(board: dict, ident: str, by: str, check: str, result: str, commit: str) -> dict:
    it = item(board, ident)
    if it["state"] != "doing" or it["owner"] != by:
        raise Refused(f"{ident} is not claimed by {by}")
    if not check.strip() or not result.strip():
        raise Refused("done needs the check that ran and its last line")
    it.update(state="done", check=check, result=result, commit=commit)
    return it


def problems(board: dict) -> list[str]:
    found = []
    loop = cycle(board)
    if loop:
        found.append(f"a loop in the order: {' after '.join(loop)}")
    for name, seat in board["seats"].items():
        for field in ("model", "why", "job"):
            if not seat.get(field):
                found.append(f"seat {name} has no {field}")
    for it in board["items"]:
        if it["place"] == "sprint":
            if it["kind"] == "issue" and it["verdict"] != "confirmed":
                found.append(f"{it['id']} is in the sprint and unconfirmed")
            if not it["size"] or not it["files"] or not it["why"]:
                found.append(f"{it['id']} is in the sprint with no size, files or reason")
        if it["state"] == "done" and not (it["check"] and it["result"]):
            found.append(f"{it['id']} is done with no check")
        if it["place"] == "filed" and it["kind"] == "issue" and it["priority"] != "P3" and not it["verdict"]:
            found.append(f"{it['id']} is {it['priority']} and no second seat has looked")
    for n, d in enumerate(board["decisions"], 1):
        if not d.get("revert"):
            found.append(f"decision D-{n} does not say how to revert it")
    return found


def cell(text: str) -> str:
    return " ".join(str(text).split()).replace("|", "\\|")


def table(head: list[str], rows: list[list[str]]) -> list[str]:
    if not rows:
        return ["None.", ""]
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    return out + ["| " + " | ".join(cell(c) for c in row) + " |" for row in rows] + [""]


def render(board: dict) -> str:
    rank = {p: n for n, p in enumerate(PRIORITIES)}
    items = sorted(board["items"], key=lambda i: (rank[i["priority"]], i["id"]))
    here = lambda place, *states: [i for i in items if i["place"] == place and (not states or i["state"] in states)]
    out = ["<!-- Written by board.py from board.json. Change it with board.py. -->", "", f"# {board['goal']}", "",
           f"Opened {board['opened']}." + (f" Closed {board['closed']}." if board["closed"] else "")]
    if board["limits"]:
        out += ["", f"Limits: {board['limits']}"]
    confirmed = sum(i["verdict"] == "confirmed" for i in items)
    out += ["", f"{len(items)} filed, {confirmed} confirmed, {len(here('refuted'))} refuted, "
                f"{sum(i['state'] == 'done' for i in items)} done.", ""]

    running = here("sprint", "doing")
    ready = [i for i in here("sprint", "open") if not blocked_by(board, i)]
    waiting = [i for i in here("sprint", "open") if blocked_by(board, i)]
    out += ["## Running", ""] + table(["Item", "Priority", "What", "Seat", "Files"],
        [[i["id"], i["priority"], i["title"], i["owner"], ", ".join(i["files"])] for i in running])
    out += ["## Can Start Now", ""] + table(["Item", "Priority", "Size", "What", "Where", "Why now", "Files"],
        [[i["id"], i["priority"], i["size"], i["title"], i["where"], i["why"], ", ".join(i["files"])] for i in ready])
    out += ["## In Series", ""] + table(["Item", "Priority", "Size", "What", "Why it waits"],
        [[i["id"], i["priority"], i["size"], i["title"], blocked_by(board, i)] for i in waiting])
    out += ["## Next", ""] + table(["Item", "Priority", "What", "Where", "Why"],
        [[i["id"], i["priority"], i["title"], i["where"], i["why"]] for i in here("next")])
    later = here("filed") + here("later")
    out += ["## Triage Later", ""] + table(["Item", "Priority", "What", "Where", "State"],
        [[i["id"], i["priority"], i["title"], i["where"],
          i["why"] or (i["verdict"] or "not verified")] for i in later])
    out += ["## Done", ""] + table(["Item", "What", "Seat", "Check", "Last line", "Commit"],
        [[i["id"], i["title"], i["owner"], i["check"], i["result"], i["commit"]] for i in items if i["state"] == "done"])
    out += ["## Decisions to Hold or Revert", ""] + table(["", "Decision", "Why", "To revert"],
        [[f"D-{n}", d["what"], d["why"], d["revert"]] for n, d in enumerate(board["decisions"], 1)])
    out += ["## Refuted", ""] + table(["Item", "What", "Evidence"],
        [[i["id"], i["title"], i["verified_how"] or i["why"]] for i in here("refuted")])
    out += ["## Not Checked", ""] + table(["Seat", "What"], [[u["by"], u["text"]] for u in board["unchecked"]])
    notes = [[i["id"], n["by"], n["text"]] for i in items for n in i["notes"]]
    out += ["## Feedback", ""] + table(["Item", "Seat", "Note"], notes)
    out += ["## Seats", ""] + table(["Seat", "Model", "Why that model", "Job"],
        [[n, s["model"], s["why"], s["job"]] for n, s in board["seats"].items()])
    return "\n".join(out).rstrip() + "\n"


def act(folder: Path, args: argparse.Namespace) -> str:
    if args.command == "init":
        if (folder / "board.json").exists():
            raise Refused(f"{folder} already has a board")
        board = json.loads(json.dumps(EMPTY))
        board.update(goal=args.goal, limits=args.limits, opened=now())
        save(folder, board)
        return f"board started: {folder / 'BOARD.md'}"
    board = load(folder)
    if args.command == "check":
        found = problems(board)
        if found:
            raise Refused("\n".join(found))
        return f"board ok: {len(board['items'])} items, {len(board['seats'])} seats"
    if args.command == "seat":
        board["seats"][args.name] = {"model": args.model, "why": args.why, "job": args.job}
        said = f"seat {args.name} on {args.model}"
    elif args.command == "file":
        it = add(board, args.by, args.title, args.priority, args.where, args.evidence, args.kind, args.fix)
        said = f"filed {it['id']}"
    elif args.command == "import":
        n = bring_in(board, json.loads(Path(args.path).read_text(encoding="utf-8")), args.by)
        said = f"read {n} findings, {len(board['items'])} on the board"
    elif args.command == "verify":
        said = f"{verify(board, args.id, args.by, args.verdict, args.evidence)['id']} {args.verdict}"
    elif args.command == "triage":
        it = triage(board, args.id, args.to, args.why, args.priority, args.size, split(args.files), split(args.after))
        said = f"{it['id']} to {it['place']}"
    elif args.command == "claim":
        said = f"{claim(board, args.id, args.by)['id']} is yours"
    elif args.command == "release":
        it = item(board, args.id)
        if it["state"] != "doing" or it["owner"] != args.by:
            raise Refused(f"{args.id} is not claimed by {args.by}")
        it.update(state="open", owner="")
        it["notes"].append({"by": args.by, "text": f"released: {args.why}"})
        said = f"{args.id} released"
    elif args.command == "done":
        said = f"{finish(board, args.id, args.by, args.check, args.result, args.commit)['id']} done"
    elif args.command == "note":
        need_seat(board, args.by)
        item(board, args.id)["notes"].append({"by": args.by, "text": args.text})
        said = f"noted on {args.id}"
    elif args.command == "decide":
        board["decisions"].append({"what": args.what, "why": args.why, "revert": args.revert, "by": args.by})
        said = f"D-{len(board['decisions'])} written"
    elif args.command == "unchecked":
        need_seat(board, args.by)
        board["unchecked"].append({"by": args.by, "text": args.text})
        said = "written"
    else:
        need_seat(board, args.by)
        running = [i for i in board["items"] if i["state"] == "doing"]
        if running:
            raise Refused("still claimed: " + ", ".join(f"{i['id']} by {i['owner']}" for i in running))
        found = problems(board)
        if found:
            raise Refused("\n".join(found))
        board["closed"] = now()
        left = [i for i in board["items"] if i["place"] in ("sprint", "next") and i["state"] != "done"]
        said = f"closed. Left: {', '.join(i['id'] for i in left) or 'none'}. Decisions: {len(board['decisions'])}."
    save(folder, board)
    return said


def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="One board for a run of several agents.")
    ap.add_argument("dir")
    sub = ap.add_subparsers(dest="command", required=True)

    def command(name: str, *positional: str, need: tuple = (), may: tuple = ()) -> argparse.ArgumentParser:
        p = sub.add_parser(name)
        for pos in positional:
            p.add_argument(pos)
        for flag in need:
            p.add_argument(f"--{flag}", required=True)
        for flag in may:
            p.add_argument(f"--{flag}", default="")
        return p
    command("init", need=("goal",), may=("limits",))
    command("seat", "name", need=("model", "why", "job"))
    p = command("file", need=("by", "title", "priority", "where", "evidence"), may=("fix",))
    p.add_argument("--kind", choices=("issue", "task"), default="issue")
    command("import", "path", may=("by",))
    p = command("verify", "id", need=("by", "evidence"))
    p.add_argument("--verdict", choices=("confirmed", "refuted"), required=True)
    p = command("triage", "id", need=("why",), may=("files", "after"))
    p.add_argument("--to", choices=PLACES[1:], required=True)
    p.add_argument("--priority", choices=PRIORITIES, default="")
    p.add_argument("--size", choices=("S", "M", "L"), default="")
    command("claim", "id", need=("by",))
    command("release", "id", need=("by", "why"))
    command("done", "id", need=("by", "check", "result"), may=("commit",))
    command("note", "id", need=("by", "text"))
    command("decide", need=("what", "why", "revert"), may=("by",))
    command("unchecked", need=("by", "text"))
    command("close", need=("by",))
    command("check")
    return ap


def run(folder: Path, *words: str) -> str:
    args = parser().parse_args([str(folder), *words])
    with held(folder):
        return act(folder, args)


def _selftest() -> None:
    def refused(*words: str) -> str:
        try:
            run(d, *words)
        except Refused as no:
            return str(no)
        raise AssertionError(f"allowed: {words}")

    with tempfile.TemporaryDirectory() as temp:
        d = Path(temp) / "run"
        run(d, "init", "--goal", "Walk the sample app")
        for seat, model in (("lead", "opus"), ("walker", "sonnet"), ("skeptic", "sonnet")):
            run(d, "seat", seat, "--model", model, "--why", "fits the job", "--job", seat)
        file = ("file", "--by", "walker", "--priority", "P1", "--evidence", "it fails")
        run(d, *file, "--title", "Save loses the note", "--where", "notes page")
        run(d, *file, "--title", "Title | cut off", "--where", "home")
        run(d, *file, "--title", "Sort is wrong", "--where", "list")
        run(d, *file, "--title", "Write the docs", "--where", "docs", "--kind", "task")
        run(d, "file", "--by", "skeptic", "--priority", "P1", "--evidence", "same", "--title", "save loses the note", "--where", "Notes page")
        board = load(d)
        assert len(board["items"]) == 4 and board["items"][0]["also"] == ["skeptic"]
        assert "no seat" in refused("file", "--by", "ghost", "--title", "x", "--priority", "P1", "--where", "y", "--evidence", "z")
        assert "filed" in refused("verify", "W-001", "--by", "skeptic", "--verdict", "confirmed", "--evidence", "e")
        sprint = ("--to", "sprint", "--why", "breaks a main flow", "--size", "S", "--files")
        assert "not confirmed" in refused("triage", "W-002", *sprint, "app/home.py")
        assert "no second seat" in refused("check")
        run(d, "verify", "W-001", "--by", "lead", "--verdict", "confirmed", "--evidence", "did it twice")
        run(d, "verify", "W-002", "--by", "skeptic", "--verdict", "confirmed", "--evidence", "seen")
        run(d, "verify", "W-003", "--by", "skeptic", "--verdict", "refuted", "--evidence", "sorts right")
        run(d, "triage", "W-001", *sprint, "app/notes/")
        run(d, "triage", "W-002", *sprint, "app/home.py")
        run(d, "triage", "W-004", *sprint, "app/notes/save.py", "--after", "W-002")
        assert "loop" in refused("triage", "W-002", *sprint, "app/home.py", "--after", "W-004")
        run(d, "claim", "W-001", "--by", "walker")
        assert "doing by walker" in refused("claim", "W-001", "--by", "lead")
        run(d, "claim", "W-002", "--by", "lead")
        assert "waits for W-002" in refused("claim", "W-004", "--by", "skeptic")
        run(d, "done", "W-002", "--by", "lead", "--check", "python3 t.py", "--result", "ok")
        assert "app/notes/save.py" in refused("claim", "W-004", "--by", "skeptic")
        assert "last line" in refused("done", "W-001", "--by", "walker", "--check", "x", "--result", " ")
        assert "not claimed by" in refused("done", "W-001", "--by", "lead", "--check", "x", "--result", "y")
        assert "still claimed" in refused("close", "--by", "lead")
        run(d, "done", "W-001", "--by", "walker", "--check", "python3 t.py", "--result", "ok", "--commit", "abc1234")
        run(d, "decide", "--what", "Save on close", "--why", "nobody presses Save", "--revert", "git revert abc1234")
        run(d, "unchecked", "--by", "walker", "--text", "dark mode")
        run(d, "note", "W-004", "--by", "lead", "--text", "keep it to a page")
        assert run(d, "close", "--by", "lead").startswith("closed. Left: W-004. Decisions: 1.")
        text = (d / "BOARD.md").read_text()
        assert "Title \\| cut off" in text and "git revert abc1234" in text and "dark mode" in text
        assert text.index("## Running") < text.index("## Can Start Now") < text.index("W-004")
        found = Path(temp) / "found.json"
        found.write_text(json.dumps([{"title": "New", "severity": "P2", "where": "w", "saw": "s", "persona": "walker",
                                      "verified": "refuted", "verifier": "not so"}]))
        run(d, "import", str(found))
        assert load(d)["items"][-1]["place"] == "refuted"
        found.write_text(json.dumps([{"persona": "walker", "issues": [{"title": "Nested", "severity": "P3", "where": "w", "saw": "s"}]}]))
        run(d, "import", str(found))
        assert load(d)["items"][-1]["title"] == "Nested"
    print("selftest ok")


def main() -> None:
    if "--selftest" in sys.argv:
        return _selftest()
    args = parser().parse_args()
    folder = Path(args.dir).expanduser()
    if args.command not in ("init",) and not (folder / "board.json").is_file():
        raise SystemExit(f"no board in {folder}; start one with init")
    try:
        with held(folder):
            print(act(folder, args))
    except Refused as no:
        raise SystemExit(str(no))


if __name__ == "__main__":
    main()
