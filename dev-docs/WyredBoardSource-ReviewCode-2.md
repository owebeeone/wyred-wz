# WyredBoardSource — CODE-AXIS REVIEW, ROUND 2 (focused re-verdict)

**Review object:** the frozen, uncommitted fixes to wyred-3d (`wyred_layout`), wyred-kicad (`route`, `_route_steps`, `layout_write`), wyred-examples (boards, `run_board_tests.py`, `run_gate.py`) and their documents, in `/private/tmp/claude-501/s/204203643053/scratchpad/rev2/tree`.
**Manifest SHA-256:** `db7e7bc56ce6730855e95677ae033893bd15e3384f6face1abe67c21947e867a`. The checksum and every listed file matched at start and end.
**Baseline:** round 1's commits: root 2707619e, wyred-3d 4cd64e95, wyred-kicad edbc1587, wyred-examples 0ceebf88, wyred-docs 679a4fc9. Sources were read from the frozen tree and the supplied diffs.
**Date:** 2026-12-26
**Axis:** Code, with the Surface section: interfaces against call sites, enforcement of what an author writes, error paths, and claims against behaviour. Adversarial and read-only. Filed verbatim by the lane owner.

**Independence note:** my last process check listed another running reviewer's command line, which showed part of one of its test scripts (adding a resistor and updating from saved positions). By then all my tests had been run and my findings formed. I used nothing from it, opened nothing in its folder, and left its processes alone.

**Verdict: NO-GO** — one P2 finding blocks. All six of my round 1 blocking findings are closed. I pre-commit to GO on a revision that resolves R2-P2-1 as specified. Its fix is small and local.

---

## 0. Evidence base

**Read in full:** `build.py`, `processes.py`, `rules.py`, `place.py`, `route.py`, `_route_steps.py`, `run_board_tests.py`, `run_route_tests.py`, the fix plan, design §§2–5.
**Read as diffs:** `words.py`, `lettering.py`, `factory.py`, `blocks.py`, `run_gate.py`, the wyred-3d README.
**Read in part:** `run_layout_tests.py` (from the placement tests on) and `docs/route.md` (its last 45 lines).

| Run | Result |
|---|---|
| Compile the corpus; build with saved tracks | Both exit 0. The board has 0 errors, 0 unconnected, 35 warnings |
| `run_board_tests.py` | PASS, 0 failed, including the four stop and kill cases |
| `run_layout_tests.py` | 34 of 34 |
| `run_route_tests.py` | PASS, 0 failed |
| My round 1 counterexamples | See the closure table |
| 12 damaged copies of the built files, checked with `--check-only` | 9 judged correctly, 3 wrongly passed (R2-P2-1) |
| 8 edited copies of the source, plus a same-source typo after a good build | R2-P3-1 |
| Real `--update-saved` run with Freerouting, after adding a rule that already holds | Exit 0 in 45 s. No part moved |
| Placement levels with a "new" part, a tighter rule, and wider spacing | A new part moved nothing else. The other two found no valid placement in a short search (3 starts, 40,000 steps) |
| 5 deliberate breaks of the fixed code, against the new tests | 4 caught, 1 missed (R2-P3-2) |

`run_gate.py` itself was read, not run.

## Problem, requirement provenance, and scope

- **Outcome and authority:** unchanged from round 1. The operator wants a wired board wholly from wyred source, by a reusable process, without late surprises.
- **Problem addressed:** yes. Each change traces to an accepted round 1 finding in the plan.
- **New machinery:** the output-folder lock, process clean-up, and search from saved positions answer findings that the plan attributes to the State review, and requirements R8, R9 and R13. I found no unsupported prerequisite.
- **Authorized components:** the fixes stay inside wyred-3d, wyred-kicad, wyred-examples, wyred-docs and dev-docs. The wyred-parts change is a separate operator request; I did not review it. The engine and contract are untouched.
- **Alternatives:** the remaining blocker has a local remedy and needs no wider change.
- **Evidence gap:** still only one board has been through the process. Design §5 now says so.

## 1. Closure of round 1 findings

| Finding | Status | What I saw |
|---|---|---|
| P2-1 names beside the wrong pin | **Closed** | 40 of 40 names are nearest their own pin. The largest offset is 0.80 mm on a 2.54 mm pitch. `GND` on J4 now lines up with pin 3 |
| P2-2 widths not enforced | **Closed** | 0 of 511 saved tracks are off their width. All VBUS and VSYS tracks at 0.127 mm now give exit 1, listing 41.27 mm and 13.67 mm "too thin" |
| P2-3 ground pad without vias | **Closed** | 9 ground vias lie in U2 pad 57, where there were none. A saved file without them is refused |
| P2-4 spacing half enforced | **Closed** | The same slide of `reg/c_out` is accepted down to 0.275 mm under `Spacing(0.3)` and refused at 0.27 mm. The gap is reported. The tolerance is the documented 0.025 mm |
| P2-5 rules dropped silently | **Closed** | Unknown parts, pins, sides and skips are refused. Disagreeing `Facing`, `Within`, `Room` and `Spacing` are refused, naming both words. Two `SolidJoint` words for one part now add up |
| P2-6 verdict can be switched off | **Closed as specified** | Loosening `unconnected_items`: exit 2. A misspelt check: exit 2. Hidden checks are printed with counts and reasons. See R2-P2-1 for a related hole that I missed in round 1 |
| P3-1 undisclosed limits | **Closed** | Design §5 lists the keep-clear word, free-standing fixed parts, and re-routing. Changing a label keeps all positions and tracks |
| P3-2 shared solid footprint | **Closed** | `left` and `right` get separate footprints with pins 1 and 2 |
| P3-3 crash with few free parts | **Closed** | Covered by a passing test with one free part and with none |
| P3-4 exit codes | **Closed for `route`** | A missing file, damaged input and a hung router give exit 2 with a code. The same class remains in `wyred_layout`: R2-P3-1 |
| P3-5 tests outside the gate | **Closed** | The board test is a gate stage with a loud skip. Route steps have their own tests |
| P3-6 help text | **Closed** | Every option has a description, and its default where it has one. Exit codes, prerequisites and the Freerouting address are given |

## 2. New findings

### [R2-P2-1] Holes closer than the factory allows still pass with exit 0

- **Root cause: local.** KiCad gives some checks the level "warning" unless told otherwise. `refuse_loose` only refuses a lower level that is *written*; nobody writes the firm ones as "error".
- **Location:** `route.py:155-162` (`refuse_loose`), `route.py:40-44` (`FIRM`), `build.py:164` (`checks` starts with only the two library checks).
- **Invariant:** design §2, "Checks for open connections, shorts and factory limits cannot be turned off". `FIRM` is described as "what a factory cannot make". R18: no design-rule errors.
- **Evidence:** a project freshly saved by this KiCad gives `hole_to_hole`, `holes_co_located` and `padstack` the level "warning". All three are in `FIRM`.
- **Reproduction:** take the built board and add one via to the layout file, then run `--check-only`. The board's own limit is 0.25 mm between holes.

| Added via (same signal) | Result |
|---|---|
| 0.02 mm from an existing via's centre, so the holes overlap | **Exit 0, "0 errors"**, one `hole_to_hole` warning |
| Exactly on an existing via | **Exit 0**, one `holes_co_located` warning |
| Inside header pin 1's plated hole | **Exit 0**, two `hole_to_hole` warnings |

- **It is reachable from source.** `PadVias("left", "1", pitch=0.5)` is accepted by the rule check and the layout step, and places vias over a plated header hole, like the third row.
- **Second effect:** `prune` (`_route_steps.py:143-144`) removes only vias with an *error*, so an added ground via with this fault would stay.
- **Impact:** a declared factory limit is not enforced. Overlapping drill hits can break a drill or be rejected by the factory, while the build says "finished". The saved board has no such fault. This existed in round 1 and I did not find it then.
- **Remedy:** write every `FIRM` check as "error" in the project that `route` checks, whatever the board file says. Refuse `PadVias` on a pad that already has a hole.
- **Closure test:** each row of the table exits 1. A test confirms that every `FIRM` code is "error" in the written `.kicad_pro`. `PadVias` on a through-hole pin is refused.

### [R2-P3-1] An ordinary mistake in the board source gives exit 1, "made, but with faults"

- **Root cause: local.** `main` catches only some exception types.
- **Location:** `build.py:606-613`; `load_source`, `build.py:52-65`.
- **Invariant:** the module, `--help` and README all say exit 1 means "made, but has faults" and exit 2 means "nothing was made".
- **Reproduction:** each of these ends in a Python traceback and exit 1:
  - `Spcing(0.3)` (`NameError`)
  - `Spacing(gap=0.3)` (`TypeError`)
  - `import blokcs` (`ModuleNotFoundError`)
  - `blocks.usbc_port(...)` (`AttributeError`)
  - `Within(..., x=0.286)` (`TypeError`)
- **Impact:** a script treats a typing mistake as a finished but faulty board. After a good build from the same source file, the folder is correctly emptied, so exit 1 then points at a board that does not exist. If the folder's last board came from a *different* source file, that older passing board stays.
- **Why P3:** the traceback names the faulty line, so a person is not misled.
- **Remedy:** wrap loading and evaluating the source in `except Exception`, and raise `LAYOUT_SOURCE` with the file, line and message. Give any other unexpected exception exit 2.
- **Closure test:** the five cases above exit 2 with `LAYOUT_SOURCE` and no board.

### [R2-P3-2] The unit test for pin names does not detect the old defect

- **Root cause: local.**
- **Location:** `run_layout_tests.py`, `test_a_pin_name_stays_nearest_its_own_pin`.
- **Reproduction:** restore round 1's behaviour with `slide = 18` in `lettering.py`. All 34 tests still pass. On the real board the same change puts `GND` beside pin 4 on both headers.
- **Mitigation:** `run_board_tests.py` checks all 40 names on the finished board, so it should catch this there. It needs KiCad, and only covers this one layout.
- **Impact:** without KiCad, the defect can return unnoticed.
- **Remedy:** use an obstacle that forces the old code to slide past half the pitch.
- **Closure test:** the test fails with `slide = 18` and passes with the fix.

### [R2-P3-3] A negative `Spacing` is accepted and permits overlapping parts

- **Root cause: local.** `rules.py` checks names and choices, not number ranges.
- **Reproduction:** `Spacing(-1.0)` on the real board is accepted, and the placement "keeps every rule".
- **Impact:** a sign mistake turns off overlap checking. This board also hides KiCad's courtyard check, so only copper faults would show it.
- **Remedy:** refuse negative `Spacing`, `Room`, `Near`, `Beside` gap and pour distances, and `Within` ranges that are reversed or outside 0 to 1.
- **Closure test:** one refused case for each.

### [R2-P3-4] The stated match of the USB pair is out of date

- **Root cause: local (documentation).**
- **Location:** `WyredBoardSourceDesign.md` §5: "about 19 mm long and within 0.3 mm of each other".
- **Evidence:** the new saved board has 20.09 mm of `usb.data.dm` and 19.23 mm of `usb.data.dp`, a difference of 0.86 mm. These are total track lengths per signal, the measure that gave 0.3 mm in round 1.
- **Impact:** small electrically at USB full speed. But a hand-written figure went stale on the first re-route.
- **Remedy:** correct it, or have the build print it.
- **Closure test:** the document's figure matches the saved file.

## 3. Would the new tests catch the old defects?

| Old defect put back | Caught? |
|---|---|
| Spacing enforced at half | Yes, `test_spacing_is_kept_in_full` |
| Disagreeing rules accepted | Yes, `test_rules_that_match_nothing_or_disagree_are_refused` |
| Missing pad vias accepted | Yes, `test_a_saved_file_is_held_against_the_source` |
| Thin tracks not counted, and firm checks loosened | Yes, four route tests fail |
| Pin names slide too far | **No** in the unit tests (R2-P3-2) |

The tests now require exit 1 *and* a real KiCad verdict, so a crash no longer counts as "caught".

## 4. Surface

- The first-day walkthrough now works from the README: the circuit command, the prerequisites, the router's address and the undo are all there.
- `--update-saved` and `--fresh` are named clearly, and refuse to run without what they need.
- `--starts`, `--tries` and `--seconds` cannot be zero or negative.
- `route` has a third mode, `--check-settings`. Its help is clear, though the examples do not need it.
- Small remaining points, below the finding bar: `route --seconds` defaults to 180 and `wyred_layout --seconds` to 60; after a failed build, a `wyred-work` folder stays in the output folder, which only the error message for failed routing points to.

## 5. Invariant analysis: attacks that failed

- **Hiding a fault through the board file:** loosened and misspelt checks are refused before anything is written.
- **Other factory limits:** a thin via ring, an undersized via, a small drill, and copper too near the edge all give exit 1.
- **Losing the ground plane:** removing it gives exit 1.
- **Lettering edits:** changing `RST` to `RESET` builds with the saved copper.
- **Moving too much:** a rule that already holds moved no part in a full real routing run. Removing one part from the saved positions and searching again moved nothing else.
- **Leftover processes and shared folders:** the suite's stop, kill and overlap cases passed, and I found no process of mine left running.
- **Old results:** a failed build from the same source leaves no board or report.
- **Widening:** it checks neighbours, pads, holes and edges. The saved board that went through it has no clearance errors.

## 6. Risks and next action

**Residual risks, below the finding bar**
- The nine vias under the chip are open 0.2 mm holes, so some solder may still be drawn in. The design says this. Ask the assembler about filled vias.
- `GP15` and `GP16` sit under screw heads. The design says this.
- The 3.3 V plane has six narrow slivers between vias, reported as warnings.
- Thin-track checking covers tracks, not the number of vias a supply passes through.
- Routing still varies between runs. The saved file is the only exact record of the copper.
- No second board has been built, so "any wyred design" remains unproven.

**Next action:** fix R2-P2-1, regenerate nothing unless the check then reports a fault, and re-run the three table cases. Fixing R2-P3-1 to R2-P3-4 in the same pass is cheap and recommended.
