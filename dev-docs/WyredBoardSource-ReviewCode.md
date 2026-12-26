# WyredBoardSource — CODE-AXIS REVIEW

**Review object:** the last commit of wyred-3d (`4cd64e95`), wyred-kicad (`edbc1587`), wyred-examples (`0ceebf88`) and wyred-docs (`679a4fc9`), taken as one process, plus `wyred_kicad/layout_write.py`. Controlling document: `dev-docs/WyredBoardSourceDesign.md` at root `2707619e`, status "built for the Easyduino RP2040, 2026-12-26".
**Baseline:** root 2707619e, wyred e20eb2bf, wyred-contract 63a40563, wyred-parts 5b57725c, wyred-3d 4cd64e95, wyred-kicad edbc1587, wyred-examples 0ceebf88, wyred-docs 679a4fc9. Sources were read from the working trees. All member trees were clean, so they equal HEAD. HEADs matched at start and end. During the review one untracked root file appeared, `dev-docs/WyredDatasheetList.md`. I did not create it and it is not in the object.
**Date:** 2026-12-26
**Axis:** Code: interfaces against call sites, enforcement of what an author writes, error paths, and whether the result does what the design document claims. Includes the Surface section. Independent, adversarial, read-only. The other axis runs in parallel; nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — six P2 findings block; there are no P0 or P1 findings. I pre-commit to GO on a revision that resolves P2-1, P2-2, P2-3, P2-4, P2-5 and P2-6 as specified.

---

## 0. Evidence base

**Read in full**
- `wyred_layout`: `words.py`, `physical.py`, `place.py`, `build.py`, `factory.py`, `shape.py`, `lettering.py`.
- `wyred_kicad`: `route.py`, `_route_steps.py`, `layout_write.py`.
- `boards/easyduino_rp2040.py`, `boards/blocks.py`, `run_board_tests.py`, `run_layout_tests.py`.
- `docs/route.md`, its copy in wyred-docs, and the READMEs of the three code repositories.
- `WyredBoardSourceDesign.md`, `WyredRequirements.md`, and `WyredBoardGenerationDesign.md` (long lines cut at 600 characters).

**Read in part:** `WyredPlacementSemantics.md` §§1–5. `WyredBoardGenerationFormats.md` was not read.

**Run** (everything written only in the reviewer's scratch folder)

| Command | Result |
|---|---|
| Compile the corpus | PASS, 0 failures |
| Build with saved tracks | Exit 0. 0 errors, 0 unconnected, 29 warnings, 12 numbers without room |
| `run_board_tests.py` | PASS, 0 failed |
| `wyred-3d/tests/run_layout_tests.py` | 23 of 23 |
| Placement search, seeds 9, 1 and 2, 400,000 steps | Seed 9 reproduces every saved position exactly. About 15 s |
| Real routing run on the saved positions, 60 s limit, offline | 0 errors, 0 unconnected; 587 tracks (saved: 600) |
| KiCad check with the board's suppressed checks turned back on | 26 suppressed violations |
| Measurement with `pcbnew` of our board and the real Easyduino | Widths, vias, pads, ground copper |
| 25 altered copies of the board class; 4 damaged copies of the built files; error-path calls | Cited in the findings |

`wyred-kicad/tests/*.py` were not run.

## Problem, requirement provenance, and scope

- **Requested outcome:** a wired PCB with all its data from wyred source, at the detail of the board on screen, by a reusable process, without being "blindsided" by late gaps. Source: the operator's words in the review brief.
- **Observed problem:** boards previously needed an existing KiCad file. That is solved for this board. The build opens no other board.
- **Prerequisites or scope changes:** none found that block. AnchorSCAD outlines and font choice trace to the operator. Freerouting was tested first (step 0.1). The engine, contract and parts repositories are unchanged, as claimed.
- **Alternatives considered:** every blocking finding has a local fix in the editable repositories. None needs a contract or engine change.
- **Authorized components:** wyred-3d, wyred-kicad, wyred-examples, wyred-docs, root dev-docs. The diff stays inside them.
- **Evidence gap:** no second board has been through the process. The ESP32-S3 design stops with `LAYOUT_FOOTPRINT: no part is chosen for core/module, ...`. That is an honest stop, but the "any processor" goal is still undemonstrated (see P3-1).
- **Optional external shortcomings:** none that block.

## 1. Findings

### [P2-1] Pin names can be printed beside the wrong pin, and four are

- **Location:** `lettering.py:309-322` (`letter`, the `shifts` list).
- **Invariant:** D6, "pin names agree with the wiring"; design §2, "Lettering comes from the wiring".
- **Cause:** a name may slide up to 18 × 0.15 = 2.7 mm along the row. The pin pitch is 2.54 mm. Nothing requires a name to stay nearest to its own pin.
- **Evidence:** distances along the row, measured in the built `EasyduinoRP2040.layout.json`:

| Printed name | Belongs to | Nearest pin | Distance to nearest | Distance to its own |
|---|---|---|---|---|
| `GND` (right header J4) | pin 3 | **pin 4, +3V3** | 0.69 mm | 1.85 mm |
| `GND` (left header J3) | pin 3 | pin 4, GP2 | 0.69 mm | 1.85 mm |
| `GP15` | J3 pin 20 | pin 19, GP14 | 1.09 mm | 1.45 mm |
| `GP16` | J4 pin 20 | pin 19, GP17 | 1.09 mm | 1.45 mm |

  The pin's real name is also printed, further inward. On J4 the row of pin 4 therefore shows `GND` close to the pin and `3.3V` beyond it.
- **Impact:** a user who wires ground to the pin beside `GND` shorts the 3.3 V supply. The build and all tests pass. Design §4 criticises the original board for wrong lettering at four pins.
- **Remedy:** limit the shift so that a name is always clearly nearest to its own pin, for example under half the pitch minus half the text height. If it does not fit, move it inward, shrink it to the factory minimum, or stop with `LAYOUT_NO_ROOM`.
- **Closure test:** for every `PinLabels` text on the finished board, the nearest pin along the row is the one it names. Add a fixture with an obstacle beside a pin.

### [P2-2] Declared track widths are not enforced, and the shipped board breaks them

- **Location:** `route.py:104-156` (`route`, `finish`); `build.py:140-152`, where the width becomes only a class default.
- **Invariant:** `Width` is "Track width for these signals". `Tracks` is "What every signal gets unless a `Width` says otherwise".
- **Evidence:** 73 of the 600 saved tracks, on 10 signals, are 0.127 mm, the factory minimum.
  - `VBUS` asks for 0.5 mm. It has 5 segments, 6.36 mm in all, at 0.127 mm. They are the only connection to the USB socket's second VBUS contact pair (A9/B4).
  - `usb.data.dm` runs 16.6 mm at 0.127 mm, while its partner `usb.data.dp` is 0.2 mm throughout. Design §5 discusses this pair and does not mention it.
  - A fresh routing run gave 79 such tracks, so this is normal router behaviour.
- **Reproduction:** set every `VBUS` and `VSYS` track to 0.127 mm in the layout file and run `wyred_kicad.route STEM --check-only`. Result: exit 0, "0 errors". KiCad compares widths only with the board minimum.
- **Impact:** a supply-width rule can be ignored completely with a clean result. The existing "track that is too thin" test uses 0.05 mm, below the factory limit, so it misses this.
- **Remedy:** after routing and in `--check-only`, compare each track with its class width. Allow a shorter, narrower neck only by a stated rule (length and minimum width). Otherwise fail. Then re-route or repair the saved board.
- **Closure test:** the reproduction above exits 1, and the saved board passes.

### [P2-3] The processor's ground pad has no vias, and the process cannot ask for any

- **Location:** `_route_steps.py:92-95` (`stitch` refuses any via in a pad); `words.py` (no word for vias in a pad); `blocks.py` `rp2040_core`.
- **Invariant:** a competent layout ties a QFN's exposed ground pad to the ground plane directly beneath it. The board being matched does so.
- **Evidence:** pad 57 of U2, the RP2040's main ground connection:

| | Ground vias in the pad | Ground vias inside the ring of pins |
|---|---|---|
| Ours | **0** | 2 |
| Real Easyduino | 17 | 18 |

  Our pad reaches the plane only through top copper, those two vias, and gaps between pins.
- **Impact:** a higher-impedance ground return for all switching current, and much weaker heat flow. The check reports 0 errors and design §5 does not list it. Any other chip with an exposed pad gets the same result.
- **Remedy:** add a word such as `PadVias(part, pin, count or pitch)`, have `rp2040_core` bring it, write the vias before routing, and exempt that pad from the stitch rule. State how solder loss into the holes is handled.
- **Closure test:** the finished board has at least the declared number of vias in U2 pad 57. Deleting them fails the build.

### [P2-4] `Spacing` and `Room` are accepted at 0.15 mm less than the author wrote

- **Location:** `place.py:196-198`. `report` counts an overlap only beyond `-plan.gap / 2`.
- **Invariant:** `Spacing` is "The smallest gap between any two parts".
- **Reproduction:** with `Spacing(0.3)`, slide `reg/c_out` toward `reg` in 0.005 mm steps. The placer still reports no broken rule at a gap of **0.155 mm**. The saved board has 7 pairs slightly under 0.3 mm (0.285 to 0.295).
- **Impact:** "keeps every rule" can be false by half. The board also turns off KiCad's `courtyards_overlap` check because "`spacing` sets ours", so nothing else measures the gap.
- **Remedy:** test against the declared gap with a small rounding tolerance, such as the 0.025 mm grid. Report the measured gap.
- **Closure test:** a pair at 0.20 mm under `Spacing(0.3)` appears in `overlapping`.

### [P2-5] Rules that match nothing, or contradict another rule, are silently dropped

- **Location:** `build.py:206` (`solid`); `place.py:73-84` (`within`, `facing`, `room`, `gap` keep the last value); `words.py:250` (subclass words come first).
- **Invariant:** R11, "Conflicts are reported, naming both rules"; `make_plan` says "Unknown parts and pins are refused here".
- **Evidence:** each was added to a copy of the real board and accepted without a message:

| Written | What happened |
|---|---|
| `SolidJoint("usbb", ("SH",))` | Unknown part. USB shell loses its solid joints |
| `SolidJoint("usb", ("SHH",))` | Unknown pin. Same loss |
| Two `SolidJoint` words for `usb` | The first is lost |
| `Facing(("usb",), 0)` on a part fixed at 180 | Ignored |
| A second, different `Facing` or `Within` for one part, or a second `Spacing` | One silently wins |
| `PartNumbers(skip=("nope",))` | Ignored |
| `Label(..., side="botom")` | Printed on top |
| Subclass adds `Spacing(1.5)` under a new name; parent has 0.2 | **The parent's 0.2 wins** |

- **Impact:** the author believes a rule holds when it does not. The last row breaks the "general to specific" order that design documents promise.
- **Remedy:** resolve every part, pin and side name in one pass. Refuse duplicates that disagree with `LAYOUT_RULES_CONFLICT`, naming both. Allow only one `Spacing`. Refuse `Facing` that contradicts a fixed position.
- **Closure test:** one refused case per row above.

### [P2-6] `Checks` can switch off the final verdict, and what it hides is never shown

- **Location:** `build.py:153-157`; `route.py:65-83` (`check`, `_faults`); `build.py:348-356` (`finish`).
- **Invariant:** R13, "Anything unrouted or broken is a failed build"; D9, "every accepted warning is listed"; `WyredBoardGenerationDesign.md` §5, "Factory limits can never be loosened"; R15, overrides "stay visible".
- **Reproduction:**
  1. `Checks("ignore", ("unconnected_items", "shorting_items"), why="x")` is accepted by the build.
  2. Remove the `usb.CC1` tracks from the built layout and check it: exit 1, "1 unconnected".
  3. Set `unconnected_items`, `track_dangling` and `via_dangling` to `ignore` in the board file and check again: **exit 0, "0 unconnected"**.
- **Also:** a misspelt code (`courtyard_overlap`) is accepted and does nothing. On the shipped board, 26 violations are suppressed (12 courtyard overlaps, 14 holes inside courtyards). The output mentions neither their number nor the `why`.
- **Impact:** a board with an open connection can be reported as finished, and the reader sees no sign of it.
- **Remedy:** refuse to lower connection, short-circuit and factory-limit checks. Refuse unknown codes. Print each suppressed code with its count and reason.
- **Closure test:** step 3 is refused; a misspelt code is refused; the normal build prints the 26 with their reasons.

### [P3-1] The design's "Limits" section omits gaps that the wider design calls necessary

- **Location:** `WyredBoardSourceDesign.md` §5; `build.py:258` (`"keepouts": []`); `build.py:300-302`.
- **Evidence:**
  - No word declares a keep-clear area. `WyredBoardGenerationDesign.md` §8 lists "Copper-free areas that a part brings with it, for the antenna" under **Now**. An ESP32-S3 module would get the ground pour under its antenna, and fixing that needs a tool change.
  - R9 and §5 of that document say changed inputs start from the saved layout. The code never does. Changing the label `RST` to `RESET` gives `LAYOUT_STALE` and requires placing and routing again.
  - No word fixes a part at chosen coordinates away from an edge.
- **Impact:** exactly the late surprise the operator asked to avoid.
- **Remedy:** list all three in §5 now, and schedule the keep-clear word before the ESP32-S3 board.
- **Closure test:** §5 names each gap; later, a fixture shows that a keep-clear area holds no copper.

### [P3-2] Two parts sharing a footprint cannot have different solid pins

- **Location:** `build.py:215-219`. Both parts use the name `<footprint>-solid`, so the later one overwrites the earlier.
- **Reproduction:** `SolidJoint("left", ("1",))` with `SolidJoint("right", ("2",))` yields one shared footprint with a single solid pin added, not two versions.
- **Impact:** one header gets the other's joints, with no message.
- **Remedy and closure test:** include the pin set in the name. The case above must give two footprints.

### [P3-3] The placer crashes when fewer than two parts are free

- **Location:** `place.py:222` and `place.py:236`.
- **Reproduction:** on the test board, with all parts fixed: `ValueError: max() iterable argument is empty`. With one free part: `ValueError: Sample larger than population`.
- **Impact:** simple adapter boards, or boards with fixed positions, end in a traceback.
- **Remedy and closure test:** skip the search when nothing is free and skip swaps with one free part. Test both.

### [P3-4] "Could not run" is reported with the exit code for "the board has faults"

- **Location:** `route.py:41-43`, `99`, `169-178`.
- **Invariant:** `docs/route.md`: exit 1 means faults, exit 2 means it could not run.
- **Reproduction:** `python -m wyred_kicad.route nope/X --check-only` prints a `FileNotFoundError` traceback and exits 1. By reading, a router or KiCad timeout (`subprocess.TimeoutExpired`) takes the same path.
- **Impact:** scripts mistake a wrong path or a hung tool for a bad board.
- **Remedy and closure test:** catch `OSError`, `ValueError` and `TimeoutExpired` and return 2. Test a missing file and a router that hangs.

### [P3-5] The new checks are outside the main gate, and the router has no test

- **Location:** `wyred-examples/run_gate.py` (no mention of `run_board_tests.py`); `wyred-kicad/tests/` (nothing for `route`).
- **Invariant:** `wyred-examples/CLAUDE.md`: board probes "MUST be gate-wired". R29: each module can be tested alone.
- **Impact:** the process can break while the gate stays green. `repair`, `stitch` and `export` are exercised only by hand; design §5 admits this for the router.
- **Remedy and closure test:** add the board test as a gate stage. Add saved-file tests for `repair` and `stitch`, with a small stand-in for the router program.

### [P3-6] The command help is not enough to use the tool

- **Location:** `build.py:359-371`; `route.py:160-166`; `wyred-3d/README.md`.
- **Evidence:** see the Surface section below.
- **Impact:** a first-time user must read code to learn defaults, prerequisites and what is written where.
- **Remedy:** show defaults, describe every argument, refuse `--update-saved` without `--saved`, correct the message and the README line.
- **Closure test:** a help-text test that every option has a description and a default, plus a refusal test.

## Surface (read cold, before code)

- **No stated defaults.** `--starts`, `--steps`, `--tries`, `--seconds` and `--passes` have defaults (20, 400000, 8, 60; 180 and 3) that `--help` does not show. `docs/route.md` does state its two.
- **No description at all** for `source`, `--parts-db`, `--out` (layout) and `--passes` (route). Neither command has a summary line saying what it does.
- **One name, two defaults:** `--seconds` is 60 in one command and 180 in the other.
- **Silent loss:** by reading `build.py:290,339`, `--update-saved` without `--saved` places and routes everything, then saves nothing.
- **Misleading message:** `--update-saved` without `--router`, when saved tracks exist, says "there are no saved tracks, so --router is needed".
- **No control of processor use:** the search and routing use all cores but two.
- **First-day walkthrough.** I had to guess:
  1. How to make `<design>.l2.json`. The help names `wyred.emit`, but the wyred-3d README gives no command for it.
  2. That wyred-kicad must sit beside wyred-3d. The path is fixed in `build.py:264` and not documented.
  3. Where Freerouting comes from. No page says.
- **Undo:** nothing is installed, and deleting `--out` removes a build. `--update-saved` overwrites the saved file, so git is the only undo; this is not stated.
- **Contradiction:** `wyred-3d/README.md` still says wyred "places parts in a row and draws no outline yet", above the section describing whole boards.
- **Good:** `LAYOUT_*` messages are specific and name the part, pin or near match. The board source file reads well, and its reasons for loosened checks are clear.

## 2. Invariant analysis

Attacks that failed; these are what a later GO would rest on.

- **Units, y direction, mirroring, angles:** every pad position worked out by the placer matches KiCad's reading of the finished board within 0.0005 mm, on both sides.
- **Connections:** 224 of 224 pins are on the circuit's signals. A swapped pin, a missing track and a moved part are all caught.
- **Header compatibility:** all 40 header pins carry the same functions, in the same order and orientation, as the real Easyduino. USB and debug connectors face the same way.
- **Repeatability:** two builds give identical neutral files, and seed 9 reproduces the saved positions exactly.
- **Staleness:** a source change is refused with `LAYOUT_STALE`.
- **Layers and area priority:** the 1.1 V area takes priority over the 3.3 V plane. Planes carry no tracks. Unknown layers, signals, join styles and part sides are refused.
- **Factory minimums** for clearance, holes and edges pass KiCad's check.
- **Design §4 numbers confirmed:** 0/0/29, 224 of 224, 12 numbers without room, and the warning breakdown. Not re-run: "7 of 20" placements and "2 of 7" routed.
- **Dependencies:** Hershey fonts, fontTools and manifold3d arrive through `anchorscad-core`, so a normal install works.
- **Hidden inputs:** no reference KiCad board is opened during a build.

## 3. Risks and next action

**Residual risks, below the finding bar**
- The crystal input signal has 19.5 mm of track and two vias, against 12.8 mm and none on the real board. `Near` limits pin distance, not track length.
- An M2 screw head can touch header pads such as VBUS. The real board shares this, and the source says so for the plastic, not for the pads.
- Saved positions are not measured against the placement rules again when they are reused.
- Freerouting gives slightly different tracks each run, so the saved file is the only exact record of the copper.

**Next action:** fix P2-1 to P2-6, regenerate the saved RP2040 board, and re-review those six closures. Do not order this board before P2-1 and P2-3 are closed.
