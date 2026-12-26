# WyredBoardSource — CODE-AXIS REVIEW, ROUND 3 (final focused re-verdict)

**Review object:** the frozen second round of fixes, `/private/tmp/claude-501/s/204203643053/scratchpad/rev3/tree`: `wyred_layout` (`build.py`, `rules.py`), `wyred_kicad/route.py`, their tests, `run_board_tests.py`, and the design document.
**Manifest SHA-256:** `b2b095470ff5776e0f4ccda01fecf9cab0283384ce38ecd2a0bb3ffc17ce6c99`. The checksum and every listed file matched at start and end.
**Baseline:** round 2's frozen tree (`db7e7bc5…`), through the supplied diffs. The saved RP2040 layout file is byte-for-byte unchanged since round 2.
**Date:** 2026-12-26
**Axis:** Code, with the Surface section. Adversarial, read-only, independent. I did not open the other reviewer's folder. Filed verbatim by the lane owner.

**Verdict: GO** — no P0, P1 or P2 is open. All five of my round 2 findings are closed. Two new P3 findings are recorded; neither blocks.

---

## 0. Evidence base

- **Read:** the wyred-3d, wyred-kicad and wyred-examples diffs, and the design document's changes. The wyred-docs diff is empty.
- **Not read:** the body of `WyredBoardSource-RemPlan-2.md`. My attempt to print it returned nothing. The closures below rest only on what I ran.

| Run | Result |
|---|---|
| Compile the corpus; build with saved tracks | Exit 0. 0 errors, 0 unconnected, 35 warnings, as in round 2 |
| `run_layout_tests.py` | 35 of 35 |
| `run_route_tests.py` | PASS, 0 failed |
| `run_board_tests.py` | PASS, 0 failed |
| 12 damaged copies of the built board | All 12 judged correctly (round 2: 9 of 12) |
| Round 1 and 2 rule probes on the real board class | All as expected |
| 7 edited copies of the board source, through the command line | See below |
| 2 deliberate breaks of the fixed code | Both caught by the new tests |

## Problem, requirement provenance, and scope

- Every code change I read answers a round 2 finding of mine, or closes a nearby hole of the same kind: the shared output and saved folder, positions saved as text, and tracks that name another signal.
- The changes stay in the authorized repositories. The engine, contract and parts repository are not touched by these diffs.
- No new prerequisite, dependency or file format was introduced.

## 1. Closure table

| Finding | Status | What I saw |
|---|---|---|
| **R2-P2-1** holes too close still pass | **Closed** | The three cases that passed in round 2 now give exit 1: overlapping holes (`hole_to_hole` error), a hole on a hole (`holes_co_located` error), a via in a header pin (two `hole_to_hole` errors). `PadVias("left", "1")` is refused: "it has a hole already" |
| **R2-P3-1** source mistakes give exit 1 | **Closed** | The four mistakes that stop the file from loading give exit 2 and `LAYOUT_SOURCE`, with file and line. `Within(x=0.286)` gives exit 2 and `LAYOUT_WORD`. No board is left in any case |
| **R2-P3-2** pin-name test misses the old defect | **Closed** | With `slide = 18` put back, `test_a_pin_name_stays_nearest_its_own_pin` now fails |
| **R2-P3-3** negative `Spacing` accepted | **Closed** | Negative `Spacing` and `Room`, and a reversed `Within`, are refused by name. `Near`, `Beside` and `Pour` are covered by passing tests |
| **R2-P3-4** USB pair figures out of date | **Closed** | The document says 20.1 and 19.2 mm. The saved file measures 20.08 and 19.23 mm |

**Round 1 closures still hold.**
- All VBUS and VSYS tracks at 0.127 mm: exit 1, listed as too thin.
- `Spacing(0.3)` accepts 0.275 mm and refuses 0.27 mm.
- Loosened or misspelt checks: exit 2.
- Unknown or disagreeing words are refused, naming them.
- The board suite confirms the 9 ground-pad vias, 40 of 40 pin names, full track widths, and that a changed label keeps every position and track.

**The new tests are effective.** Removing the line that makes the firm checks errors fails four route tests.

## 2. New findings

### [R3-P3-1] `PadVias` on an unsuitable pad is refused only after placement, and its reason is not in the final error

- **Local.** `build.py`, `pad_vias`, first called from `lay_out`. The rule check in `rules.py` tests only that the pin exists.
- **Invariant:** the first line of `rules.py`: "Look over all of a board's words before anything is placed".
- **Reproduction:** add `PadVias("left", "1")` and build with `--update-saved`. The build places parts, prints the `LAYOUT_PIN` reason for that placement, treats it as a failed placement, then places every part afresh. It ends with `LAYOUT_UNROUTED: none of 1 placements could be routed cleanly`, exit 2.
- **Impact:** wasted search time, and a last line that blames routing. The true reason is printed, but higher up. No bad board is made.
- **Remedy:** test the pad's hole, signal, size and pitch in `look_over`. None of them depends on position.
- **Closure test:** the case above stops before any "placement" line, with `LAYOUT_PIN` as the final message.

### [R3-P3-2] A size given as text is reported as a fault in the program

- **Local.** `build.py`: `fixed_spots` calculates with the values of `Rows`, `AtEdge` and `Mounting` before `look_over` checks them.
- **Reproduction:** `Rows("left", "right", spacing="17.78", …)` gives a traceback and `LAYOUT_BUG: this should not happen; no board was made`, exit 2.
- **Impact:** the author is told the tool is broken, when a quoted number is the cause. The exit code is right and nothing is left behind.
- **Remedy:** run the number checks before `fixed_spots`. Add `AtEdge` (`angle`, `overhang`, `shift`), `Mounting` (`inset`), `Rows` and `Facing` (`angle`); overhang and shift may be negative.
- **Closure test:** a quoted number in each of those words gives `LAYOUT_WORD`, naming the attribute.

## 3. Attacks on the new code that failed

- **Firm checks:** they are now written as errors inside `route`, whatever the board file says. The saved board still has no error, so it never depended on the gap.
- **Reading widths from the finished board:** it lists the same thin tracks as before (41.27 and 13.67 mm), and closes the case where a track names another signal.
- **Shared output and saved folder:** the direct, linked and `--update-saved` cases are refused with the saved file intact, by the board suite. By reading, the check comes before anything is cleared.
- **Messages for source mistakes:** the line reported is the author's own, also when the fault comes from calling a helper in `blocks.py`.

## 4. Surface

No option, name or default changed. The source-error messages are a clear improvement: they name the file, the line and the mistake. The two P3 findings above are the remaining places where a first-time author would be sent the wrong way.

## 5. Residual risks and next action

- Only one board has been through the process. "Any wyred design" stays unproven until a second one, such as the ESP32-S3, is built. The missing keep-clear word is needed first, and the design says so.
- The nine vias under the chip are open 0.2 mm holes; ask the assembler about them before ordering.
- Pin tables and ratings are not yet checked against datasheets, so passing these checks does not show that the board works.
- Tracks differ between routing runs. The saved file is the only exact record of the copper.
- `GP15` and `GP16` are hidden by screw heads once the board is mounted.

**Next action:** accept and commit this tree. Take R3-P3-1 and R3-P3-2 as ordinary follow-up work; no further review round is needed for them.
