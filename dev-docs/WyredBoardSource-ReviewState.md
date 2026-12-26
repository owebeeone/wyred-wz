# WYRED BOARD FROM SOURCE — STATE-AXIS REVIEW

**Review object:** last commit (`HEAD~1..HEAD`) of wyred-3d, wyred-kicad, wyred-examples and wyred-docs, taken as one process: wyred source to a routed, checked KiCad board. Includes `wyred_kicad/layout_write.py`. Controlling document: `dev-docs/WyredBoardSourceDesign.md` ("built for the Easyduino RP2040, 2026-12-26").
**Baseline:** root 2707619e, wyred e20eb2bf, wyred-contract 63a40563, wyred-parts 5b57725c, wyred-3d 4cd64e95, wyred-kicad edbc1587, wyred-examples 0ceebf88, wyred-docs 679a4fc9. Sources were read from the working trees. The member trees were clean at the start and at the end.
**Date:** 2026-12-26
**Axis:** State: durable-state semantics and adversity (saved record, outputs, crashes, races, false PASS). Independent, adversarial, read-only. The other axis runs in parallel; nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — nine P2 findings block; five P3 findings do not. No P0 or P1. I pre-commit to GO on a revision that resolves P2-1 to P2-9 as specified.

The saved board itself builds and passes KiCad, and its pins match the circuit. The blocking problems are in the process around it: what a PASS covers, what the saved record is trusted for, and what happens after a failure.

---

## 0. Evidence base

**Tuple.** All eight HEADs matched at the start. All eight matched again after the last build experiment; the final command (one stale-record build) was followed by a re-check of root and the four object repositories only. During the review, two untracked files appeared in root `dev-docs/`: `WyredBoardSource-ReviewCode.md` and `WyredDatasheetList.md`. I opened neither. The first looks like the other axis's report.

**Read in full:** `wyred_layout/{build,factory,place,physical,words,shape,lettering,__main__}.py`; `wyred_kicad/{route,_route_steps}.py`; `run_board_tests.py`; `boards/{easyduino_rp2040,blocks}.py`; `WyredBoardSourceDesign.md`; `docs/route.md`.
**Read nearly in full:** `layout_write.py`; `wyred-3d/tests/run_layout_tests.py`.
**Read in part, by search:** `layout_read.py`, `kicad_adapter.py`, `boardbuild.py`, `run_gate.py`, `WyredBoardGenerationDesign.md` (including "The saved layout"), `WyredBoardGenerationFormats.md`, `WyredRequirements.md` (R9), the READMEs and CLAUDE.md files.

**Listed commands**

| Command | Result |
|---|---|
| `wyred.emit` | PASS |
| Build with the saved record | exit 0: 0 errors, 0 unconnected, 29 warnings |
| `run_board_tests.py` | PASS, 0 failed |
| `wyred-3d/tests/run_layout_tests.py` | 23 of 23 |
| wyred-kicad layout, export and roundtrip tests | pass |

The other wyred-kicad tests were not run.

**Experiments**, all on copies in my own folder:
- 21 damaged records or neutral files.
- A failing `kicad-cli` placed first on PATH.
- Routers that were absent, silent, writing garbage, or hanging.
- Six pairs of builds sharing one folder.
- SIGTERM during placement and during routing.
- Four real placements (seeds 1–4).
- Two real offline Freerouting runs on the seed 4 placement, the second with every repair step traced.

Two checks replaced functions in memory and are marked as such below.

**Not tested:** a full 20-placement `--update-saved` run, a full disk, power loss, SIGINT, another KiCad or router version, any system but macOS. A harness safety check refused one of my scripts because it contained an `rm`; I re-ran the test without the deletion.

## Problem, requirement provenance, and scope

- **Requested outcome (operator):** a fully generated PCB with all data coming from wyred source, as a reusable, modular process, with no late surprises ("I don't want to get blindsided").
- **Observed problem:** before this commit there was no path from source to a routed board. This object supplies one and it works for the RP2040 from saved tracks.
- **Prerequisites:** none unsupported. KiCad and Freerouting are existing tools, and `WyredBoardGenerationDesign.md` sets the policy of using an existing router. AnchorSCAD for the outline is the operator's own instruction.
- **Scope:** changes are confined to the four editable repositories and root `dev-docs`. The engine, contract and parts database are untouched. I found no unauthorized expansion.
- **Alternatives:** every remedy below is local to `build.py`, `route.py`, `_route_steps.py` or the tests. None needs a dependency, contract or engine change.
- **Evidence gap:** I did not establish how many of the 5 placements that failed routing (§4, "2 of 7") failed because of P2-1. One placement I ran did.
- **Optional external shortcomings:** none recorded.

## 1. Findings

### [P2-1] The ground-via step ignores the hole-to-copper limit, spoils good routing, and the repair loop cannot see it
- **Location:** `_route_steps.py:80-101` (`clear`); `route.py:129-130, 139-143`.
- **Invariant:** the process must not add faults, and "KiCad checks each result, rejected tracks are removed and routed again".
- **Cause:** `clear` tests a new via against pads using the class clearance (0.15 mm). It never receives `limits.hole_to_copper` (0.19 mm). `repair` is then given the report on the board *before* vias were added, so it cannot see this fault.
- **Reproduction:** seed 4, which "keeps every rule", with the real router. Trace:
  - `routed0`: 0 errors, 0 unconnected.
  - After `stitch`: 4 `hole_clearance` errors, all from one GND via 0.189 mm from screw hole H2.
  - `repair`: "REMOVED 0". The second pass gave the identical result.
  - A normal three-pass run printed `4 errors, 0 unconnected` three times and exited 1.
- **Impact:** a cleanly routed board is rejected, and every repair pass is wasted on it. This lowers the success rate on every new board, and may explain part of "2 of 7".
- **Correction:** pass the hole-to-copper, hole-to-hole and edge limits into `stitch` and use them. Also repair from the report on the joined board, or drop added vias that KiCad rejects.
- **Closure test:** a small board with a bare hole beside a poured area. Stitching must give no `hole_clearance` error. Separately, a via planted too close must be removed by the loop.

### [P2-2] A board passes with supply tracks far thinner than the source asks
- **Location:** `build.py:146-152` (width becomes a net class only); `route.py:65-83` (the only check); saved record.
- **Invariant:** `Width` is documented as "Track width for these signals". The source says `Width(("VBUS","VSYS"), 0.5)`.
- **Evidence:** the committed record has five VBUS segments on the top layer at 0.127 mm, 6.4 mm in total. They link the USB socket's two VBUS pads, at x = 8.1 and x = 12.9. In all, 73 of 600 segments are 0.127 mm, although the source's default is 0.2.
- **Reproduction:** set every VBUS and VSYS track in a copy of the record to 0.127. The build exits 0 with the same 0 errors and 29 warnings. KiCad enforces only the factory minimum.
- **Impact:** PASS does not mean the copper rules were kept, and neither the build output nor the design's Limits section says so. This is the track that carries the board's supply. The test "a track that is too thin" uses 0.05 mm, below the factory limit, so it does not cover this.
- **Correction:** after routing and on every build, compare each track with its class width. Fail, or list net, length and width against a stated neck-down allowance in the source.
- **Closure test:** the all-0.127 record must not pass silently, and the present 6.4 mm must be fixed or explicitly allowed and reported.

### [P2-3] The saved record is trusted for positions that the source fixes, and nothing checks them
- **Location:** `build.py:288-299`. `fixed` is calculated, then ignored on the saved path. `fingerprint` (238-246) covers the inputs only, not the record's contents, its `format`, or the version of the code that interprets the words.
- **Invariant:** source is authority and the record is only a record. `LAYOUT_RULE_BROKEN` is defined as "A hard rule fails on the finished board".
- **Reproduction:**
  - Record copy with `mounting/4` moved 0.3 mm: exit 0, "whose inputs have not changed". The same for `mounting/1` moved 0.15 mm.
  - `fixed_spots` replaced in memory to put `mounting/4` at x = 17.3: exit 0, and the board still has 17.0. This is what happens after any fix to `Rows`, `AtEdge` or `Mounting`.
  - Record with `format` set to `wyred.layout/99`: exit 0.
- **Impact:** a screw hole can be somewhere the source does not say, with a PASS. A correction to placement code never reaches a saved board, and nobody is told.
- **Correction:** on the saved path, require the saved position of every source-fixed part to equal the calculated one. Re-run the placement rule report. Check `format`. Refuse with `LAYOUT_STALE` or `LAYOUT_RULE_BROKEN`.
- **Closure test:** the three cases above are all refused by code.

### [P2-4] Two builds sharing an output folder can report PASS for a board they did not make
- **Location:** `build.py:271-275, 297-299, 350`; `route.py:152-156`. Fixed file names, no lock, and files re-read from disk by a child process.
- **Reproduction:** build A uses a record with no tracks (alone: exit 1, 165 unconnected). Build B uses the good record and starts 0.1, 0.2 or 0.3 s later in the same `--out`. In all three cases A exits 0 with "0 errors, 0 unconnected". At 0.1 s, B, the good one, exits 2. At 0.4 s, A fails with "Failed to load board".
- **Impact:** a false PASS, and spurious failures.
- **Correction:** build in a private temporary folder and move the finished set into place. Or hold an exclusive lock on `--out` and refuse a second build.
- **Closure test:** overlapping builds of a bad and a good record never give exit 0 for the bad one.

### [P2-5] Stopping a build, or a router time-out, leaves processes running
- **Location:** `build.py:267, 306, 331`; `route.py:99`.
- **Reproduction:**
  - SIGTERM during placement: both workers kept running at about 98 % CPU. They then stayed as idle processes with parent 1, still present 53 s later.
  - SIGTERM during routing: the `wyred_kicad.route` process, the router and the router's own child all kept running.
  - Router time-out: only the direct child is killed. A grandchild (`sleep 333`) survived with parent 1. The Freerouting build used here is a single native program, so this third case affects wrapper-script routers.
- **Impact:** with the defaults, up to 20 placement workers or 8 routers can be left behind by one stopped build. A surviving route step also goes on writing into `tryN` while a new build uses the same folder.
- **Correction:** start children in their own process group. End the group on time-out, SIGTERM and SIGINT. Have workers exit when the parent is gone.
- **Closure test:** terminate a build in each phase; no descendant remains after a few seconds.

### [P2-6] "Could not run" is reported with the exit code for "the board has faults"
- **Location:** `route.py:176` and `build.py:376` catch only their own exception types. `docs/route.md` promises exit 1 for board faults and exit 2 for "could not run".
- **Reproduction:**
  - A router that hangs: uncaught `TimeoutExpired`, exit 1.
  - A saved record that is truncated, empty, missing `inputs`, or missing one part: a raw `JSONDecodeError` or `KeyError`, exit 1, no code and no advice to use `--update-saved`.
- **Impact:** callers cannot tell a bad board from a broken run. The board tests are weakened too: `damaged(...) == 1` (`run_board_tests.py:130`) would count a crash as "caught".
- **Correction:** turn time-outs, unreadable files and malformed records into coded errors with exit 2. In the tests, also require the "KiCad: N errors" line.
- **Closure test:** each case above exits 2 with a stable code, and a deliberately crashing check does not count as "caught".

### [P2-7] After a failed build, the old clean report sits beside a new, unfilled board
- **Location:** `route.py:46-51, 152-156`; `build.py:348-356`.
- **Reproduction:** a good build into folder X. Then a build into X from the record with no tracks, with a `kicad-cli` that fails. Exit is 2, but X now holds the new unfilled `.kicad_pcb` and new neutral files beside the previous `check.json`, which says 0 errors and 0 unconnected. The output still ends "board: …/EasyduinoRP2040.kicad_pcb".
- **Impact:** anyone who opens the folder later sees a clean report for a board that was never checked. That board had no tracks at all.
- **Correction:** delete the old report and board before starting, and publish the set only when complete. Do not print "board:" on exit 2. Record the board file's hash with the report.
- **Closure test:** after any exit 2, no `check.json` from an earlier run remains, and no unfilled board is under the final name.

### [P2-8] Ignoring KiCad's "unconnected" check gives "0 unconnected" and exit 0 for a board with no tracks
- **Location:** `build.py:154-157`; `route.py:76-83, 179-182`.
- **Invariant:** "Exit 0 means no errors and nothing unconnected."
- **Reproduction:** `checks` set to `{"unconnected_items": "ignore"}`, tracks and vias emptied. Result: "0 errors, 0 unconnected", exit 0. `Checks` in the source accepts any code, given a reason.
- **Impact:** the headline claim can be false. Even legitimate exceptions, such as this board's three ignored courtyard checks, never appear in the result. KiCad's report has an `ignored_checks` list that the process drops.
- **Correction:** refuse to loosen connection and short-circuit checks. Print the codes the source loosened, with their reasons, beside the result.
- **Closure test:** the case above is refused, and a normal build lists its loosened checks.

### [P2-9] Any edit to the source discards every position, against requirement R9, and this is not disclosed
- **Location:** `build.py:238-246, 291-308`; `place.py:219`. The search always starts from random positions.
- **Requirement:** R9, "Adding one resistor moves nothing outside its own group", which `WyredRequirements.md:261` says holds for parts. `WyredBoardGenerationDesign.md`, "The saved layout": "Changed inputs start from it, which gives stability (R9)."
- **Reproduction:** change the printed label "RST" to "RES". The build stops with `LAYOUT_STALE` (source changed) and tells the user to run `--update-saved`, which places and routes everything afresh. Nothing passes the old positions to the search.
- **Impact:** one letter of printing costs the whole layout. By the design's own numbers only 2 of 20 placements finish cleanly. The source design says old tracks are refused, but its Limits section does not say that positions are lost.
- **Correction:** at minimum, separate lettering, title and reasons from the part of the key that guards positions and tracks, so such edits keep them. Then either start the search from the saved positions, or record in Limits, for the operator to accept, that R9 does not hold yet.
- **Closure test:** a lettering edit keeps every position and track and still passes. For a circuit edit, R9 holds or the limit is stated.

### [P3-1] `--update-saved` without `--saved` saves nothing and does not say so
- **Location:** `build.py:290, 339`; `main` 366-367.
- **Reproduction:** with the search and router replaced in memory by the saved result, `saved=None, update_saved=True` returned 0 with no "saved" line and no warning.
- **Impact:** a long search and routing run is not kept.
- **Correction and test:** refuse the combination at argument parsing, with a test.

### [P3-2] The saved record is overwritten in place
- **Location:** `build.py:37-39, 341`.
- **Sequence:** `write_text` empties the good record, then writes about 250 KB. A kill or full disk in between leaves a truncated file. By inspection; I tested the resulting truncated state (P2-6), not the interruption itself.
- **Impact:** the last good record is lost unless it was committed.
- **Correction and test:** write a temporary file in the same folder, sync it, then `os.replace`. Test by failing the write midway.

### [P3-3] Router failures point to a deleted log and are reported as an unroutable design
- **Location:** `route.py:101, 114`; `build.py:326-345`.
- **Reproduction:** with a silent or absent router the message says "see …/router.log" inside a temporary folder that is already gone (confirmed missing). In a full build with a router that writes garbage, the final result is `LAYOUT_UNROUTED: none of 2 placements could be routed cleanly`, although no routing took place.
- **Impact:** the user is sent to adjust board rules when the tool is broken.
- **Correction and test:** keep the log beside the output. If every attempt ended with exit 2, raise `LAYOUT_ROUTER`. Test with a silent router.

### [P3-4] A misspelled check name in `Checks` is accepted
- **Location:** `build.py:157`; `layout_write.py`, `project()`, which validates the level but not the code.
- **Reproduction:** `checks: {"clearence": "ignore"}` gives exit 0 with no message.
- **Impact:** an author who tightens a check to "error" with a typing slip believes it is active.
- **Correction and test:** validate against KiCad's known codes and refuse others, with a test.

### [P3-5] The board test is not part of the gate
- **Location:** `run_gate.py` has no reference to `run_board_tests.py`; `wyred-examples/CLAUDE.md` says "Board-agreement probes run here and MUST be gate-wired".
- **Impact:** a change to a footprint or the circuit can make the saved board stale while the gate passes. The test also returns 0 when KiCad is absent.
- **Correction and test:** add a stage that runs it when wyred-3d's environment and KiCad exist, with the gate's usual loud skip. Confirm that a changed footprint fails the gate.

## 2. Invariant analysis

**Attacks that failed (the process held):**

| Attack | Result |
|---|---|
| All tracks removed | exit 1, 165 unconnected |
| One track moved to a plane layer | exit 1, 1 unconnected |
| Chip pins 10 and 11 swapped | exit 1, short and 2 unconnected |
| LED turned by 180° | exit 1, 8 errors |
| Header moved 0.05 mm; USB socket moved 0.05 mm | exit 1, clearance errors |
| One via on the wrong net | exit 1, 4 errors |
| All copper areas removed; ground plane removed | exit 1, 142 and 3 unconnected |
| One track labelled with the wrong net | exit 0, but correct: KiCad took the net from the pads, and the board's track nets equalled the original's |
| Source changed | refused, `LAYOUT_STALE` |
| `kicad-cli` failing at the fill step | exit 2 |
| Router absent, silent, or writing garbage | exit 2 from the route step |

**Held by reading or by the runs above**
- **Repair loop:** it is bounded by `--passes`. It can remove a good track that shares an end point with a rejected one, but the best result is kept and the final board is checked again. I found no path where it hides a violation.
- **Old router output:** the session file is deleted before each run, so an earlier one is not reused.
- **Router exit status:** it is ignored, but incomplete output appears as unconnected pins.
- **Update after a failed run:** the record is written only after the final check passes, so a failed run cannot replace a good one.
- **"No other board file is read":** I found no such read in the build path.
- **Determinism:** the three neutral files were byte-identical in two builds. The placer uses a seeded generator, and two routing runs of seed 4 gave the same error counts. Router time limits depend on machine load, so an identical re-route is not guaranteed.

**What the tests do not prove**
- That track widths, hole positions, header spacing or lettering match the source.
- Anything about routing, stitching or repair. The tests never run them; the design says this of the router.
- That pin tables or footprints are right. The pin check compares the board with the circuit that generated it. This is deferred, and the design says so.

## 3. Risks and next action

**Residual risks below the finding bar**
- `made_by.router` holds only the program's file name, so a record cannot show which router version made it. Pinning versions is deferred; noting the version is cheap.
- Up to eight routers run at once under a wall-clock limit, so a busy machine may lower the success rate.
- `_route_steps.py` puts its KiCad import and export calls inside `assert`. With `PYTHONOPTIMIZE` set they would be skipped. From reading, the board check would then fail rather than pass.

**Next action:** one remediation round on P2-1 to P2-9. Start with P2-1, because it raises the routing success rate that the rest depends on. Then P2-2 and P2-3, because they concern whether the saved board matches its source. If P2-2 is fixed by re-routing, choose the new saved board only after P2-1 is in.
