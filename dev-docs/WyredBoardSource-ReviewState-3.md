# WYRED BOARD FROM SOURCE — STATE-AXIS REVIEW, ROUND 3 (FINAL FOCUSED RE-VERDICT)

**Review object:** the frozen copy `/private/tmp/claude-501/s/204203643053/scratchpad/rev3/tree`. The SHA-256 of `MANIFEST` is b2b095470ff5776e0f4ccda01fecf9cab0283384ce38ecd2a0bb3ffc17ce6c99. The checksum and every file in the manifest matched at the start and at the end.
**Baseline:** the round 2 frozen copy (manifest db7e7bc5…), and the supplied diffs since then. All code was read and run from the frozen copy; altered code ran only in my own folder.
**Date:** 2026-12-26
**Axis:** State: durable-state semantics and adversity. Independent, adversarial, read-only. I did not open the other axis's folder. Filed verbatim by the lane owner.

**Verdict: GO** — no P0, P1 or P2 is open. All four of my round 2 findings are closed on what I saw. Three new P3 findings do not block.

---

## 0. Evidence base

**Read:** the fix plan for round 2; the diffs of `build.py`, `rules.py`, `route.py`, the three test files and the design document.

**Tests run on the frozen copy**

| Test | Result |
|---|---|
| `run_board_tests.py` | PASS, 0 failed |
| `run_route_tests.py` | PASS, 0 failed |
| `wyred-3d/tests/run_layout_tests.py` | 35 of 35 |

**My own experiments**
- 8 saved records and 9 board sources, clean and faulty.
- 7 builds with the output folder equal to the saved folder.
- The nine old defects from round 2, put back one at a time.
- Two failure cases after a board has passed. For these I replaced the search and routing in memory with the saved result.

**Not run:** the real router (its steps are unchanged since round 2, when I did run it), `run_gate.py` as a whole, a full disk, power loss, any system but macOS.

## Problem, requirement provenance, and scope

- **Requested outcome and authority:** unchanged. The operator wants a finished board from source by a reusable process, without late surprises.
- **Observed problem:** the open findings of round 2. Every change I read traces to one of them in the fix plan.
- **Prerequisites and scope:** no new dependency. Code changes are in wyred-3d and wyred-kicad, tests in those and wyred-examples, and one corrected line in the design. No reference-only component was changed by these fixes.
- **Alternatives:** the remedies are local, as asked.
- **Evidence gaps:** none that block.

## Closure of earlier findings

| Finding | State | What I saw |
|---|---|---|
| R2-P2-1 source mistakes give exit 1 (rest of round 1's P2-6) | **Closed** | Misspelt word, misspelt option, missing module and missing attribute: `LAYOUT_SOURCE` with file and line, exit 2. Positions written as text, `NaN`, `true` or `null`: `LAYOUT_SAVED`, exit 2 |
| R2-P2-2 output folder equal to saved folder deletes the record | **Closed** | Refused with exit 2 in all 7 cases, and the record's hash was unchanged. The cases include a link in either place, a different spelling of the path, and `--update-saved` with and without `--fresh` |
| R2-P3-1 width check trusts names in the layout file | **Closed** | VBUS tracks labelled as another signal at 0.2 mm: exit 1, "too thin: VBUS: 41.27 mm at 0.2 mm wide, not 0.5" |
| R2-P3-2 tests miss the via, prune and widen fixes | **Closed** | Each of the three defects, put back, now makes `run_route_tests.py` fail. The other six old defects also still make a test fail |

**Round 1 closures still hold.**
- The suites pass, including the four stop tests, the shared-folder test, the failed-build test and the kept-positions test.
- My own checks of a moved screw hole, thin supply tracks, a loosened connection check and a new label gave the same good results as in round 2.

## 1. New findings

None of these gives a false PASS.

### [R3-P3-1] If the record cannot be saved, a finished board is reported as "nothing was made"
- **Location:** `build.py`, `build`: `finish` publishes the board, then `write_json(kept, …)` may fail. `main` turns that into exit 2.
- **Invariant:** "Exit 2: nothing was made."
- **Reproduction:** `--update-saved` with a saved folder that cannot be written to. The build prints "0 errors, 0 unconnected" and "board: …", then `LAYOUT_FILES: a file is missing or damaged: PermissionError`, exit 2. All six result files are in the output folder.
- **Impact:** a confusing message after a long routing run. The positions and tracks are not lost: they are in the published `NAME.layout.json`.
- **Remedy:** check that the saved folder can be written to before searching. If saving still fails, say that the board is complete, that its layout was not saved, and where the layout is.
- **Closure test:** a read-only saved folder is refused before any placement.
- **Root cause:** local.

### [R3-P3-2] A saved folder inside the build's own work folder is deleted after "saved" is printed
- **Location:** `build.py`: the new guard is skipped when the saved folder does not exist yet (`saved.exists() and …`). `shutil.rmtree(job.work)` runs after saving.
- **Reproduction:** `--out OUT --saved OUT/wyred-work/keep --update-saved`, with `keep` not yet there. Exit 0, "saved positions and tracks in …", and the file is gone.
- **Impact:** a false "saved" message. Very unlikely in practice, since it means naming the internal work folder.
- **Remedy:** apply the path comparison whether or not the folder exists.
- **Closure test:** the command above is refused.
- **Root cause:** local.

### [R3-P3-3] A wrongly typed value in the source is reported as a bug in the program
- **Location:** `build.py`, `_Job.__init__`: `fixed_spots` uses the values before `look_over` checks them, and angles are not among the checked sizes.
- **Invariant:** the fix plan says any mistake in the board's file gives `LAYOUT_SOURCE` with file and line.
- **Reproduction:** `AtEdge("usb", "north", angle="180", …)`: a traceback, then `LAYOUT_BUG: this should not happen; no board was made`, exit 2.
- **Impact:** the author is told the program is at fault. The exit code is right.
- **Remedy:** check the types of angles, insets, shifts and overhangs, and run that check before positions are calculated.
- **Closure test:** the case above gives a coded message that names the word.
- **Root cause:** local.

## 2. Invariant analysis

**Attacks on the new code that failed**
- **Source errors:** other failures while the file loads, such as a division by zero, also give file and line. Errors that wyred itself raises keep their own code.
- **Folder guard:** it runs before the lock and before anything is removed, so a refused build leaves the folder exactly as it was.
- **Firm checks as errors:** the clean board still passes with every firm check set to "error" in the project, so the stricter setting brings no false fault here.
- **Widths from the finished board:** the clean board shows no thin tracks after KiCad's rounding.
- **New test with a stand-in router:** it takes the whole loop through widening, joining and pruning, and reacts to each defect put back.

## 3. Risks and next action

**Residual risks below the finding bar**
- A source file that itself calls `SystemExit(1)` ends the build with exit 1 and no message.
- From round 2, still true: the length limit of a `neck` applies to each thin run separately; `made_by.router` holds no version; routing succeeds for some placements only, as the design says.
- A PASS still does not cover datasheet pins and ratings, which is deferred and stated.

**Next action:** accept and commit, subject to the other axis. The three P3 findings can be fixed at any time and need no further review round on this axis.
