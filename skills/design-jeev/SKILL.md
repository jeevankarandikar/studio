---
name: design-jeev
description: >-
  Design, build and review a product interface in any stack: web, SwiftUI, AppKit,
  UIKit, Compose, Flutter, React Native or a terminal UI. Use to explore a new visual
  direction, to ship or polish UI in the real code, and to review an interface before
  release. Do not use for ordinary nonvisual coding, Figma files, video, or document
  work.
version: 7.0.0
user-invocable: true
argument-hint: "[explore | ship | review]"
---

# Design

Three stages: explore a direction, ship it in the real code, review it before release. Enter at the stage the request names. What the person asks for wins over anything here, except access minimums.

## Before any stage

- Work in the project's own stack, components and tokens. Never add a second UI framework or styling system.
- Read `DESIGN.md` at the repository root, or the design document the project's agent instructions name. It holds the canon, tokens, banned assets, surfaces and decisions. If there is none, draft one from [references/design-md-template.md](references/design-md-template.md) by reading the code. During a review, report the missing file and write nothing.
- Follow the canon it names. For Apple platforms, open the Human Interface Guidelines page for the surface before quoting it.
- A brand system named in `DESIGN.md` decides color, type, logo and voice.
- Use only fonts, icons and UI kits whose license the project has accepted.

## Explore

- Show real alternatives with real content, on a design canvas or a preview route. They differ in structure; two colorings of one layout count as one.
- Write the chosen direction into `DESIGN.md` with its tokens, and what was rejected and why.

## Ship

- Values come from tokens. For a focused adjustment, change only what was asked.
- Run the interface and look at it at the smallest and largest sizes, in light and dark, with the keyboard, and with reduced motion on. Look at the empty, loading, error and very long states, and at the menus, dialogs, error text and settings the change touches.
- A rule a script can measure is worth a check in the build: clipped text, contrast, a font that failed to load, values outside the tokens. Put the defect back once to prove the check fails.
- If the code departs from `DESIGN.md`, change the file in the same work. Record under Checked what was looked at, and call untested behavior untested.

## Review

- Run [references/review.md](references/review.md) on the rendered interface. For Apple-style web UI, also run [references/apple-hig-checklist.md](references/apple-hig-checklist.md). For a venue, local business or marketing site, also run [references/site-checklist.md](references/site-checklist.md).
- Report findings as P0, P1 or P2, each with a location and the change to make.
- The reviewer is not the builder. Where the harness has subagents, give a fresh one the rendered surfaces and the requirement, and keep the builder's reasoning out of the brief.
