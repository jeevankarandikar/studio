---
name: tools-and-checks
description: >-
  Pick the best free tool for a job, and check finished work of any kind. Use before making
  3D models, renders, scans, CAD and 3D-printed parts, circuit boards, buildings, video, audio,
  motion graphics or simulations, without being told which tool. Use before handing over or reviewing a page,
  app, animation, video, photo, slides, document, chart or model. Do not use for ordinary coding.
version: 0.1.0
user-invocable: true
argument-hint: "[what to make or check]"
---

# Tools and checks

## Pick a tool

Choose by what the person needs to end up with, say the choice in one line, and start. A tool they name wins. If the best one is missing, install it where that is allowed; otherwise give them the install command and say what the fallback costs.

| To make | Use | Check before handing over |
| --- | --- | --- |
| A 3D scene, render or animation | Blender, run from Python with no window | Look at it from every side, then reopen the saved file |
| A 3D model for a web page | Blender to glTF, then glTF-Transform, shown with three.js | Load it in the real page |
| A part with real dimensions | build123d or CadQuery. Deliver STEP for editing and STL for printing | Volume and size against the numbers asked for, and a closed mesh |
| A simple printable shape | OpenSCAD. It cannot write STEP | The same |
| A change to someone's CAD file | FreeCAD, from `freecadcmd` | Reopen the export |
| A circuit board | KiCad | `kicad-cli pcb drc --exit-code-violations`, KiCad 8 or later |
| A cut, join or conversion of video or audio | FFmpeg | `ffprobe`, then as for video below |
| A motion graphic | skill-issue's own video engine, which renders HTML scenes. Use it through the `motion` skill if that is installed, or clone https://github.com/jeevankarandikar/skill-issue and follow `video/README.md`. HyperFrames is the other choice | As for video below |
| A physics or robot simulation | MuJoCo | One case you can work out by hand |
| A building model | IfcOpenShell | Reopen the IFC file |

Not tried here, so say so when you suggest them: COLMAP for 3D from photos, OpenFOAM for airflow, Bonsai in Blender for editing a building by hand.

For anything in 3D, get rough shapes and one cheap preview right before adding detail. Keep parts separate and named so they can be changed.

## Check the work

Use whatever can open the real thing: a browser, computer use, or exported pages and frames. If nothing here can open it, say so and don't call it checked.

| Work | How to check it |
| --- | --- |
| Web page | Load it on a slow connection with nothing cached. Nothing jumps or arrives late |
| App | Use the built app from a first launch. Resize it, fill it with a long name and email, one item, a missing picture, and nothing, then quit and reopen it |
| Cursor animation | Record it. Move in, across and out, slowly and fast, and leave halfway through. Nothing sticks, lags or jumps. Then try touch, where there is no hover |
| Scroll animation | Record it. Scroll slowly, fast, back up, and stop halfway. Reload partway down. Nothing stays hidden or jumps. Then try touch and a phone size |
| Any motion in an interface | Turn reduced motion on. Everything must still be there and work |
| Video or film | Play it all at the size it will be shown. Then look at frames from start to end, above all at each cut, the first and the last. Text stays up long enough to read, and sound matches the picture |
| 3D animation | Render all of it small first and look at the frames. Nothing passes through anything else, floats or pops. Then look at final frames at full size for noise and missing textures |
| Photo or still render | Look at full size for crop, sharpness, color, and wrong hands, letters or edges. Then look at it where it will be used |
| Slides | Export or present them, and look at every one. Nothing overflows or overlaps. The titles alone, in order, tell the story |
| Document | Open it as the reader will get it. Follow every link and do every step as written. Look at page breaks and tables |
| Writing | Read it as the person it is for: the main point comes first, and nothing is left to guess |
| Chart or spreadsheet | Work out a few numbers again from the source. Look at the axes, labels and units, and recalculate the formulas |

With FFmpeg, this puts a clip's frames on sheets you can look at, two a second:

```bash
ffmpeg -i clip.mp4 -vf "fps=2,scale=480:-2,tile=4x4" sheet-%02d.png
```
