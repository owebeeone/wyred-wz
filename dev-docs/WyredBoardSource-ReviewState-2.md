# WYRED BOARD FROM SOURCE — STATE-AXIS REVIEW, ROUND 2 (FOCUSED RE-VERDICT)

**Review object:** the uncommitted fixes, as the frozen copy `/private/tmp/claude-501/s/204203643053/scratchpad/rev2/tree`. The SHA-256 of `MANIFEST` is db7e7bc56ce6730855e95677ae033893bd15e3384f6face1abe67c21947e867a. The checksum and every file in the manifest matched at the start and at the end.
**Baseline:** round 1's commits (wyred-3d 4cd64e95, wyred-kicad edbc1587, wyred-examples 0ceebf88, wyred-docs 679a4fc9) and the supplied diffs. All code was read and run from the frozen copy. Altered code ran only in my own folder.
**Date:** 2026-12-26
**Axis:** State: durable-state semantics and adversity. Independent, adversarial, read-only. I did not look at the other axis's folder or at any round 2 report. Filed verbatim by the lane owner.

**Verdict: NO-GO** — two P2 findings block. One is what remains of round 1's P2-6. The other was introduced by the fixes. Both are local and small. Two P3 findings do not block. I pre-commit to GO on a revision that resolves R2-P2-1 and R2-P2-2 as specified.

Eight of my nine round 1 blockers are closed on evidence I saw myself. The new design (lock, private work folder, publish at the end, process groups, saved record held against the source) withstood every other attack listed in section 2.

---

## 0. Evidence base

**Read afresh:** `build.py`, `processes.py`, `rules.py`, `place.py`, `route.py`, `_route_steps.py`, `run_board_tests.py`, `run_route_tests.py`; the diffs of `words.py`, `factory.py`, `lettering.py`, `layout_write.py` and `docs/route.md`; the fix plan; sections 2 to 5 of `WyredBoardSourceDesign.md`; the board-source part of the wyred-3d README; the new stage in `run_gate.py`.

**Tests run on the frozen copy**

| Test | Result |
|---|---|
| `run_board_tests.py` | PASS, 0 failed |
| `run_route_tests.py` | PASS, 0 failed |
| `wyred-3d/tests/run_layout_tests.py` | 34 of 34 |

**My own experiments**
- 13 saved records (one clean, the rest damaged or altered) and 7 edited sources.
- Seven pairs of overlapping builds in one folder.
- Six stop tests: SIGTERM, SIGINT and SIGKILL, each during placement and during routing.
- Three broken routers, and a failing `kicad-cli`.
- The via step alone, on round 1's failing placement, with the fix and with the old defect put back.
- Two real builds with Freerouting: one with a resistor added to the circuit, one with `--fresh` and four placements.
- Nine old defects put back one at a time into copies, to see whether the new unit tests notice.

**Not tested:** `run_gate.py` as a whole, a full 20-placement search, a full disk, power loss, any system but macOS.

## Problem, requirement provenance, and scope

- **Outcome and authority:** unchanged from round 1. The operator wants a fully generated board from source, by a reusable process, without late surprises. The operator asked for this review loop.
- **Observed problem:** the fifteen blocking findings of round 1. Each change I read traces to a finding in the fix plan, or to the operator's separate request about part makers.
- **New prerequisites:** none. The fixes use the standard library and the tools already in use.
- **Scope:** the changes stay in wyred-3d, wyred-kicad, wyred-examples, wyred-docs and root `dev-docs`. The wyred-parts diff and the parts names and lock are the separate request; I treated them as context. The new words `PadVias` and `neck` answer findings and are justified.
- **Alternatives:** both blocking remedies are a few lines in `build.py`. Nothing broader is needed.
- **Limits now stated:** no copper-free area, no free placement point, and a full re-route after any copper change. That is adequate disclosure.
- **Evidence gaps:** none that block.

## Closure of round 1 findings

| Finding | State | What I saw |
|---|---|---|
| P2-1 added vias break a good board | **Closed** | Round 1's failing placement (seed 4), its ground vias removed, then the via step alone: 66 vias, 0 errors, 0 unconnected. With the old defect put back: 4 `hole_clearance` errors, as in round 1; `prune` then removed 1 via and left 0 errors |
| P2-2 supply tracks too thin | **Closed** | All VBUS and VSYS tracks at 0.127 mm: exit 1. The saved board's tracks are 0.5 mm (supply) and 0.2 mm (others). See R2-P3-1 for a narrow gap |
| P2-3 saved positions trusted | **Closed** | `mounting/4` moved 0.3 mm and `mounting/1` moved 0.15 mm: both `LAYOUT_RULE_BROKEN`, exit 2. Format `wyred.layout/99`: `LAYOUT_SAVED`, exit 2 |
| P2-4 two builds in one folder | **Closed** | Seven overlaps from 0 to 1.0 s: the bad record never gave exit 0. The second build was refused each time with `LAYOUT_BUSY` |
| P2-5 processes left behind | **Closed** | All six stop tests: 4 to 6 processes before, none 5 s after |
| P2-6 "could not run" reported as "has faults" | **Open in part** | Truncated, empty, incomplete and wrong-form records, and broken routers: coded message, exit 2. Faulty source files still exit 1: see R2-P2-1 |
| P2-7 old report beside a new board | **Closed** | Good build, then a failing KiCad: exit 2, and no board or report left. The same when the source stops loading |
| P2-8 checks switched off | **Closed** | Ignoring `unconnected_items`: refused, exit 2. A normal build lists all 5 checks that are off, with counts and reasons |
| P2-9 any edit loses all positions | **Closed** | "RST" to "RES": exit 0 from the saved record; the board test confirms every position and track is kept. One added resistor, real router: exit 0 in 107 s, **no existing part moved**, saved |
| P3-1 `--update-saved` alone | **Closed** | Refused, exit 2 |
| P3-2 record overwritten in place | **Closed** | By reading: written to a second file, then `os.replace`. It does not sync to disk first |
| P3-3 lost router log, wrong diagnosis | **Closed** | A silent router gives `LAYOUT_ROUTER`, and the log it names exists |
| P3-4 misspelt check | **Closed** | "clearence": refused, exit 2 |
| P3-5 board test not in the gate | **Closed** | By reading: the stage is there, with a loud skip. I did not run the gate |

## 1. New findings

### [R2-P2-1] An ordinary mistake in the board source still gives exit 1, "made, but has faults"
- **Location:** `build.py`, `main`: only `OSError, ValueError, LookupError, SyntaxError` are turned into exit 2. `load_source` runs the user's file.
- **Invariant:** the documented codes: "Exit 1: it was made, but has faults. Exit 2: nothing was made."
- **Reproduction:** each of these ends in a Python traceback with exit 1, and nothing is made:
  - A misspelt word, `Lable("RST", …)`: `NameError`.
  - A misspelt option, `Label(…, besides=…)`: `TypeError`.
  - `import blockz`: `ModuleNotFoundError`.
  - A missing attribute, `Spacing(0.3).nope`.
  - A saved record with a position written as text, `"17.0"`. `read_saved` accepts it because `float("17.0")` works, then the comparison raises `TypeError`.
- **Impact:** misspelling is the most likely mistake when writing a board. A script or agent that trusts the exit code treats "nothing was made" as "a board with faults". This is the rest of round 1's P2-6.
- **Remedy:** in `load_source`, catch any `Exception` from running the file and raise `LAYOUT_SOURCE` with the file, line and message. In `read_saved`, require real numbers. In `main`, let any other exception also end with exit 2, keeping its traceback for diagnosis.
- **Closure test:** the five cases above exit 2 with a code. An unexpected internal error also never exits 1.
- **Root cause:** local.

### [R2-P2-2] A build whose output folder is the saved folder deletes the saved record
- **Location:** `build.py`: `RESULTS` includes `layout.json`; `build` calls `_clear(out, job.name)` before it reads `kept`. Both files are called `NAME.layout.json`.
- **Invariant:** a build without `--update-saved` must not change the saved record, and a failure may lose progress but not the last good result.
- **Reproduction:** put the good record in folder F and run the build with `--out F --saved F`, without `--update-saved`. Result: `LAYOUT_ROUTER: positions and tracks must be chosen`, exit 2, and the record is gone from F. With `--update-saved` and a router the record is also gone; the build then starts afresh and failed with exit 2.
- **Impact:** positions and tracks are lost unless they were committed. In round 1's code the same command rewrote the file with the same positions and tracks, so the fix for P2-7 introduced this. The README warns that git is the only undo only for updates. I rate it P2, not higher, because it needs this one combination of folders and a committed copy survives.
- **Remedy:** refuse when `--out` and `--saved` resolve to the same folder, before anything is removed. Compare resolved paths, so that links are covered.
- **Closure test:** both commands are refused with exit 2 and the record is unchanged, byte for byte. Repeat with a symbolic link to the folder.
- **Root cause:** local.

### [R2-P3-1] The width check trusts the signal names in the layout file, not those on the finished board
- **Location:** `route.py`, `finish`: `thin_tracks(files["board"], files["layout"]["tracks"])`.
- **Invariant:** "Every piece of track has the width its signal asks for."
- **Reproduction:** in a copy of the record, label every VBUS track `core.flash.qspi.clk` and make it 0.2 mm wide. KiCad gives the tracks their true signal from the pads. The finished board has 17 VBUS segments at 0.2 mm instead of 0.5, and the build exits 0 with no width message.
- **Impact:** a false PASS, but only after someone edits the record by hand. Freshly routed tracks take their signal from KiCad's own board.
- **Remedy:** measure the tracks read back from the finished board, as `judge` already does inside `route`. Or refuse a record whose track names differ from KiCad's.
- **Closure test:** the record above gives exit 1 or 2.
- **Root cause:** local.

### [R2-P3-2] The new tests would not notice if the via, prune or widen fixes were lost
- **Location:** `run_route_tests.py`, `steps`, and the absence of any test that takes `route()` through a successful pass.
- **Reproduction:** I put old behaviour back, one change at a time, and `run_route_tests.py` still passed in full:
  - `hole_gap` set to 0 in `stitch`. This is the old defect of P2-1: on round 1's placement it gives 4 errors.
  - `route()` never calling `prune`.
  - `route()` never calling `widen`.
- **Cause:** the test board's vias come from the grid search, which stays inside the filled copper and so keeps clear of the hole anyway. The fault arises when a small loose piece of copper gets a via. The `prune` and `widen` steps are tested directly, but not their use in the loop.
- **Impact:** the test line "none too near the bare hole" gives confidence it has not earned, and P2-1 could return unseen.
- **Remedy:** add a small loose ground piece beside the hole. Add a stand-in router that writes a valid session file with one track that is too thin, and check the final result.
- **Closure test:** each of the three changes above makes a test fail.
- **Root cause:** local.

**Tests that do catch the old defects.** Each of these made a unit test fail when put back: thin tracks not counted; firm checks loosened; process groups not ended; saved fixed positions not compared; saved positions not used as a start; lock removed.

## 2. Invariant analysis

**Attacks on the new parts that failed**
- **Lock:** the system releases it when a build ends or is killed. Its note of what a source made there clears old results even if that source no longer loads.
- **Publishing:** old results go first, the report goes in last, and all work happens in a private folder. I found no order of steps that leaves a report beside a different board.
- **Stopping:** SIGINT, SIGTERM and SIGKILL left nothing running, including the router's own child.
- **Search from saved positions:** the added resistor was placed with everything else held. If the held positions cannot be routed, the build says "placing every part afresh"; the design states this.
- **Router limits:** with the source's width as the router's minimum, no board with thin supply tracks came through. In the `--fresh` run both placements failed with unconnected pins and exit 2, so it failed closed.
- **Vias in pads:** the board test shows a record without them is refused. Fixed vias with a changed drill gave exit 1.
- **Damaged track entry** (`null`): exit 2, and nothing published.

**What a PASS now covers:** KiCad's errors, open connections, track widths, fixed positions, placement rules and pad vias. It still does not cover datasheet pins and ratings, or lettering positions beyond the board test.

## 3. Risks and next action

**Residual risks below the finding bar**
- `neck` limits each connected thin run. Ten 0.99 mm necks joined by 0.01 mm full-width links are all accepted under a 1 mm limit, and a thin branch that ends half-way along another thin piece counts separately. This board uses no neck.
- If wyred-kicad fails for another reason during the settings check, the message is headed `LAYOUT_LOOSENED` (from reading).
- `made_by.router` still holds only a file name, not a version.
- Routing success remains uncertain: with seeds 1 to 4 placed afresh, 2 placements kept the rules and neither routed cleanly. The design says routing succeeds for some placements only.

**Next action:** fix R2-P2-1 and R2-P2-2, with their closure tests. R2-P3-1 and R2-P3-2 are small enough to take in the same change. The re-check then needs only the seven commands named in the two P2 findings.
