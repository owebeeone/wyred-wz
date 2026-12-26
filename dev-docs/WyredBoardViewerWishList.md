# Board viewer wish list

Collected on 2026-12-26 while looking at the Easyduino RP2040 model. This is a list to
agree on, not a plan, and none of it has been started.

"Where" says what would have to change: **AnchorSCAD** (its viewer and PythonOpenSCAD),
the **3D page** that `wyred-3d` writes, or the **new wyred viewer** described in
`WyredDesktopDesignPlan.md`.

## Asked for

| # | What you want | What exists now | Where |
|---|---|---|---|
| 1 | **Click a pad and see what it is:** part, pin and signal, such as "C14 pin 1, +3.3V" | The scene file already has the pin and signal of every pad. In AnchorSCAD all pads on a side are one entry | Easiest in the 3D page. In AnchorSCAD, an entry per pad would add 245 to this board's list |
| 2 | **Go from there to the source code** that put the part or connection there | Boards read from KiCad have no wyred source, so for them it could only lead to the KiCad file. For wyred's own designs, what the build records about source lines needs checking | New wyred viewer |
| 3 | **Group the parts list:** all the resistors, all the capacitors, folding and switching together | Names start with the kind, so kinds sit together. The viewer drops part names for Python models | AnchorSCAD, or the new viewer |

## Mentioned in passing: keep or drop?

These came up on the voice call. Strike out any that shouldn't be here.

| # | What | What exists now | Where |
|---|---|---|---|
| 4 | **Finer kinds:** resistors by size, and by job (pull-up; filter or timing capacitor) | Size is in the footprint name. Some jobs could be guessed from the signals a part joins. You said this isn't a priority | `wyred-3d` data, then any viewer |
| 5 | **Select all and unselect all** in the parts list, for example to see only the mask | You remember it being there and couldn't find it. Not looked into | AnchorSCAD |
| 6 | **A window that stays responsive** while a full board loads | Cause not found. See finding 2 in `AnchorScadFindingsFromBoards.md` | AnchorSCAD |

## To decide before starting

**One viewer or two?** Items 1 and 2 need to know about pins, signals and source code, which
AnchorSCAD has no reason to know. Items 3, 5 and 6 would help any AnchorSCAD model.

Suggested split: put 3, 5 and 6 in AnchorSCAD, and 1, 2 and 4 in the wyred viewer, whose
plan already includes clicking and layers. Item 1 could come sooner in the 3D page.
