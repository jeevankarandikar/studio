---
name: learn-from-feedback
description: Use when the person points out a fault in work you or another agent made, such as text that is cut off, odd wording, a broken flow or something you should have seen. Fixes it everywhere and makes sure the next session catches it.
---

# Learn from feedback

The person should have to say a thing once.

1. Fix it, and fix the same fault everywhere else it appears.
2. Name the kind of mistake, not the one case. "A label covers what it belongs to" catches the next one. "The first card is too high" doesn't.
3. Stop it coming back, with the first of these that works:
   - Change the shared component, style or type so the wrong version can't be written.
   - Add a check to the project's own tests or check command. Run it on the version the person saw, where it must fail, and on your fix, where it must pass. Its message says how to fix the fault.
   - If only eyes can judge it, add one line to the instruction file the project already has. If other people work on the project, show them the line first.
4. If it is this person's taste, it goes in this project's `DESIGN.md` or `CLAUDE.md` and no further. If it is a plain mistake that could happen in any project, offer one line for the instructions they keep for every project, such as `~/.claude/CLAUDE.md`. Add it only after they say yes.
5. End your reply with what will catch it next time.

If a line about it was already there, it didn't work. Turn it into a check or rewrite it. Don't add a second one.

Skip steps 2 to 5 for a new request or a change of mind. Those aren't mistakes. Describe the fault in your own words and don't quote the person, since the project may be public.

When a new model comes out, keep the checks. Do a few real jobs without the written lines, and delete each one whose mistake doesn't come back.
