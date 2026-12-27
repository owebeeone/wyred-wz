# WyredTestJigDesign — SAFETY-AXIS REVIEW, ROUND 5

**Review object:** `dev-docs/WyredTestJigDesign.md`, sha256 `400202794ee29db8839035aca570fe9b50de2aae2583cc3f70fe1d3adb82cc43`, DRAFT, sixth version, 27 December 2026. With it, `dev-docs/WyredTestJigDesign-RemPlan-4.md`, sha256 `61cc3f90017aa0ea7e9073868c8ccb8d63439a539c2cdc84773a6aca4b76faaf`
**Baseline:** workspace `/Volumes/projects/limbo/wyred-wz`, root HEAD `d677100b8cd9c7c5d5f5c12664069e737719fa2a`. Both documents are uncommitted and were read from the working tree. HEAD and both hashes were the same at the start and the end.
**Date:** 27 December 2026
**Axis:** Safety: what the text permits to go wrong. Independent, adversarial, read-only. This is the only review of this round, so it also covers the consistency of the changed text. Its scope is the four round-4 findings, the residual risks taken up, and every line of the diff. Filed verbatim by the lane owner.

**Verdict: GO** — no P0, P1 or P2 is open. P2-17, P2-18, P3-8 and P3-9 are closed. Four new P3 findings do not block. None is architectural, and each needs one or two sentences.

---

## Prior-finding closure table

| ID | Disposition claimed | Verified on the new text | Status |
|---|---|---|---|
| P2-17 three failed enrolments lock a new jig | Three failures do not block `enrol` or `golden` | Blank jig, three failed `enrol` runs: a fourth is allowed, because `enrol` is blocked only by what blocks `golden`, less the enrolment itself. After success, the golden run releases production. Three failed production runs still need a golden run. Clear is no longer part of the way out, and the count survives a restart | **Closed**; see P3-11 for a second board type |
| P2-18 a gauge in the nest is a `fault` | New state `service` | Enter with an empty nest, lay each gauge, measure, store, remove the gauge, leave. The sensors are not judged meanwhile. The test loops are outside the nest sensor's view. Both calibration calls accept the state | **Closed**; see P3-10 |
| P3-8 limit of the open-pin test | Share of the open-line value; 55% and 25% | One meaning now. All recalculated cases go the right way; see below | **Closed** |
| P3-9 plug used in step 2 | Own step 2a | Step table, event table and lever request agree. An open VBUS pin ends as `fail` with `contact`, a missing diode as a board fault, and the plug is back before step 10 | **Closed** |

**Open-pin readings, recalculated** as a share of the open-line value (0.1875 V, which the text rounds to 0.19 V), after 3 ms:

| Line and limit | Good pin | Capacitors halved | 1 kΩ pin | 19 Ω short | Largest pin that passes | Its error in step 2 |
|---|---|---|---|---|---|---|
| 5V, 55% | 27% | 47% | 59%, found | 2% | about 820 Ω | -5.2% |
| 3V3, 25% | 7% | 13% | 53%, found | 2% | about 240 Ω | -1.6% |

A pin between a good one and these limits passes step 1. If it makes a rail read too low in step 2, the text now says "contact or board", which is true. Otherwise step 5 finds it.

**Residual risks of round 4 that the plan says it took up**

| Risk | Result |
|---|---|
| Two sensor rows match a closed lid | "The first row that matches counts" settles it. I tried the rows in order: no wrong board reaches `loaded` |
| Robot and `board judged` | Taken up, but the field has no stated value in some cases: P3-12 |
| Stuck relay | Row present. The run is aborted, and the board is not judged |
| `enrolled` after `releasing`, and the right in `/batch` | Both corrected |
| Test loops, relay contacts | Both stated |

## Changed-range analysis

| Changed part | Attack | Result |
|---|---|---|
| `service`, entry | From another state; by Wi-Fi; on a jig that is not ready | Only by a held button at the jig, only in `empty`, ready or not. This works on a blank jig |
| `service`, while in it | Start, drive, feed, package, batch, emergency stop | `POST /runs` gives 409. Packages, firmware and batch need `empty`. Nothing can move or be fed, so an emergency stop has nothing left to do |
| `service`, exit | Gauge left in, plug forward, stuck feeler, power loss, bench supply attached | A gauge prevents the exit. A plug left forward becomes a `fault` that can be cleared. A stuck feeler ends in "not ready" after a restart. An attached bench supply is not noticed: P3-10 |
| Calibration calls | What each accepts, and where | Measuring only in `service`; storing also in `empty`, which step 2 of the setup needs. No call reads the reference: P3-13 |
| Step 2a | Feed exclusion, limit, EN, timeout, robot without a plug | Feed off before each move, 100 mA, EN low. Skipped when the plug cannot be used. A timeout gives `fault` with the plug recoverable |
| Three-in-a-row row | New jig, restart, two types | P3-11 for two types |
| Relay row | Reference on a board | Unchanged from round 4: it cannot reach a pin |
| Header line and links | Consistency | "Have not been reviewed" was true when written, and should be updated with this verdict |

## 0. Evidence base

**Read this round**
- The complete diff from round 4 to round 5, and `WyredTestJigDesign-RemPlan-4.md`.
- The design, lines 140 to 172 and 219 to the end. Lines outside these ranges are unchanged by the diff, apart from the header.

**Calculated (read-only Python):** open-pin readings for pins of 0 to 1 kΩ and shorts of 5 and 19 Ω, with full and halved capacitors and the 15 kΩ divider. Also the largest pin that each limit passes.

**Carried forward from round 4:** the parts on VBUS, 5V and 3V3, and their capacitors, from the board sources and saved layouts.

**Not verified:** the capacitors' value at 0.2 V, a relay part, and the other items in section 10. No build or test was run.

## Problem, requirement provenance, and scope

- **Authority:** the coordinator reports the operator's words of 27 December 2026: "Yes. Review again."
- **Added:** one state, one conditional test step, two changed limits, one event row and clarifications. Each traces to a round-4 finding or residual risk.
- **Components:** the jig's firmware behaviour and text only. No new part is added. The relay row gains a requirement on its contacts.
- **Reference-only items:** the ESP32 boards, AnchorSCAD and Espressif's libraries are untouched.
- **Alternatives:** `service` is the remedy I specified. A gauge exception inside `empty` would have been smaller, but less clear.
- **Conclusion:** no unauthorized expansion, no unsupported prerequisite, and no evidence gap that blocks the document as a draft design.

## 1. Findings

### [P3-10] The jig can leave `service` with the bench supply still connected
- **Location:** section 7, `service`, "Leaves to"; section 6, "A new jig", steps 1 and 2.
- **Violated invariant:** nothing may drive a board that has no power, beyond the 0.2 V of step 1.
- **Sequence:**
  1. The maintainer calibrates with a bench supply clipped to the test loops, which are joined to the spring pins.
  2. The loops are outside the nest sensor's view, on purpose. Leaving `service` asks only for an empty nest and free feelers.
  3. With the clips still on, Clear gives `empty`. The next instruction is to run a chosen board.
  4. The board touches the pins. If the supply was last set near 5 V on the 3V3 line, the board gets more than the modules' 3.6 V limit. Step 1 comes too late.
- **Impact:** bounded. It needs a slip by a trained person, at commissioning or once a year, and harms one board, though probably the one meant to be golden.
- **Root cause class:** not architectural.
- **Remedy:** before leaving `service`, and after a restart, read the three lines at the pins, and stay not ready unless each is below 0.3 V. Add "remove the bench supply" to step 1.
- **Closure test:** with 1 V on any one test loop, the jig does not become ready, and says why.
- **Type:** new, in changed text.

### [P3-11] Failed enrolments of a second board type stop production of the first
- **Location:** section 7, reasons table, row "Three runs in a row failed", and the sentence below the table.
- **Violated invariant:** a reason for not being ready should block only what it puts in doubt, and its way out should be reachable.
- **Sequence:** a jig produces C5 boards. A maintainer tries to enrol the first S31 board, and three runs fail because of its new limits. The row blocks `production` without naming a type. The way out is a golden run "of that type", but no S31 is enrolled. C5 production waits until an S31 enrolment succeeds, although a C5 golden run would show that the jig is sound. If the three failures were of different types, "that type" has no meaning.
- **Impact:** bounded. `enrol` may be repeated, so the exit exists, and the stop is on the safe side. It can still cost production time. This is not the lock of P2-17, which had no exit at all.
- **Root cause class:** not architectural.
- **Remedy:** do not count `enrol` runs, or release each type by a golden run of that type. After contact failures, which concern every type, let a golden run of any enrolled type release the jig.
- **Closure test:** three failed S31 enrolments, then a C5 golden run: C5 production is ready.
- **Type:** new, in changed text.

### [P3-12] `board judged` has no stated value for the combined reasons
- **Location:** section 6: "contact or board" (rails in step 2, and the 12 signal pins), `VBUS contact or diode`, and "The robot's program must read this field".
- **Violated invariant:** a field that decides where a board goes must have a defined value in every result.
- **Sequence:** `board judged: no` is defined for the reason `contact`. A 3V3 rail that reads low in step 2 gives "contact or board", and the text does not say which value the field has. One author writes "yes", and a good board goes to the fail tray. Another writes "no", and a bad board is retested. The text also does not say whether these reasons count as "a contact reason" for the stop after three.
- **Impact:** bounded. No bad board passes, and three failures in the same step stop the jig in any case.
- **Root cause class:** not architectural.
- **Remedy:** add a small table of reasons with two columns: `board judged`, and "counts as contact". For the combined reasons, "no" is the safer choice, with a limit on retests for one MAC or one loading place.
- **Closure test:** every reason that the design names appears in the table once.
- **Type:** new consequence of changed text. The combined reasons existed in round 4; the field was not yet something the robot must obey.

### [P3-13] No call reads the voltage reference for the first calibration
- **Location:** section 7, `POST /calibration/measure` ("Reads the three lines and the feelers now") and `PUT /calibration` ("reference readings"); section 6, "Voltage reference ... since the calibration".
- **Violated invariant:** every stored calibration value needs a documented way to be measured.
- **Sequence:** the check before each board compares with the reference readings stored at calibration. `PUT /calibration` must supply them, but the measuring call reads only the lines and the feelers. Step 1 of the setup does not mention the reference.
- **Impact:** bounded. An author must guess. If the jig stores its own first automatic reading instead, that may happen long after the meter comparison and hide a change in between.
- **Root cause class:** not architectural.
- **Remedy:** let the measuring call also read the reference through the relays, directly after the meter comparison, and say so in step 1.
- **Closure test:** the setup walk names the source of every value that `PUT /calibration` stores.
- **Type:** present in round 4 and missed by me then. The changed row for the measuring call still leaves it out.

## 2. Invariant analysis

Attacks that failed:

- **Locking a blank jig.** Failed enrolments, restarts and a missing golden board all leave `enrol` available.
- **`service` as a way round the safeguards.** It cannot start a run, feed a board, move a drive or load a program, and it cannot be entered from a distance.
- **Leaving `service` with something in the nest.** The exit needs an empty nest and free feelers, also after a restart.
- **A shorted board called a contact failure.** Shorts read about 2% or less and go on to the short test.
- **A good board with weak capacitors called an open pin.** Half the capacitance still leaves both lines under their limits.
- **Both feeds on in step 2a.** The feed is off before the plug moves, and the gates exclude both.
- **Plug left in after step 2a.** `releasing` needs the plug back before the result is stored, and the wired "safe to enter" loop still depends on it.
- **A stuck relay blamed on a board.** The run is aborted with the reason "relay".
- **A skipped golden check after three failures.** Production needs a golden run that passes, and a restart does not clear the count.

## 3. Risks and next action

Residual risks below the finding bar:

- "Safe to enter" stays closed in `service`, because it is wired to the clamp and plug only. The robot must also see the state `empty`. Setting the mode switch to `manual` before `service` would be a simple extra rule.
- After a stuck relay is reported, the fault can be cleared and the next run aborts again. A check that each line reads 0 V after the reference check would find it before a board is placed.
- In step 2a, also reading VBUS at its pad would show whether the plug really delivers power, before the diode is blamed.
- Section 10's open items remain conditions for the circuit and the layout: spring pin, feed switch, capacitors at 0.2 V, centre of mass, force on the can and plug size.

**Next action:** accept the design on this axis. The four P3 items are short text changes that can be made before the schematic starts, and they need no further review round here. The operator's four choices in section 11 are the next decision.
