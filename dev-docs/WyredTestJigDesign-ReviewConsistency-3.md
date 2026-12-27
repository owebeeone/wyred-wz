# WyredTestJigDesign — CONSISTENCY-AXIS REVIEW, ROUND 3

**Review object:** `dev-docs/WyredTestJigDesign.md`, sha256 `525b53de4ceef067dd59b2f590197a0497fb0208a8afa9efeee6dceedef06117`, DRAFT, design only, fourth version, 27 December 2026
**Baseline:** root HEAD `d677100b8cd9c7c5d5f5c12664069e737719fa2a`. Remediation plan `dev-docs/WyredTestJigDesign-RemPlan-2.md`, sha256 `e2bcf10dc7f2421a57fa1c8984cbabbd92be74d32dab6e43a1854c641e2ebf28`. The files are uncommitted and were read from the working tree. HEAD and both hashes matched at the start and at the end. Both saved ESP32 layouts still had their round-1 hashes.
**Date:** 27 December 2026
**Axis:** Consistency: the document against itself, its controlling documents and the board sources, plus the SURFACE section. Independent, adversarial, read-only. The other axis runs in parallel; I have not seen its round-3 report. Filed verbatim by the lane owner.

**Verdict: GO** — no P0, P1 or P2 is open. All my earlier findings are closed. Four new P3 findings are recorded; none blocks, and none is architectural.

---

## Prior-finding closure table

| ID | Disposition claimed | Verified on the new text | Status |
|---|---|---|---|
| R2-P2-1 normal end is a fault | New state `releasing` | The result is stored before `releasing`. There the opening clamp and moving feelers are "**expected**". In `testing` the same event still gives `fault` | **Closed** |
| R2-P2-2 golden run refused | Reasons listed against purposes | "Golden board due" blocks `production` only. The reply table says "ready for this purpose". Every reason has a way out | **Closed** |
| R2-P2-3 manual order | Board in, lid closed, Start; LCD asks for the lever | The plug now leaves "back" only in step 8, where the event table allows it. Each request has 60 s | **Closed** |
| R2-P2-4 manual settings | `GET`, `PUT /batch` | Default (none), loss at restart, display, purpose and its return to `production` are all stated | **Closed** |
| R2-P2-5 5V contact check | Moved to step 5, 50 mA or more | The diode now adds 0.8 mV by my calculation. A 10 Ω pin gives 14 mV, against a 7 mV limit. The cases are clearly apart | **Closed** |
| R2-P3-1 manual without network | Clear button; verdict before the lid opens | The verdict appears on entry to `releasing`. The button works in every fault | **Closed** |
| R2-P3-2 two boards | Claim removed; the clamp finds them | A stack cannot reach "closed", and no feed is on before that | **Closed** |
| R2-P3-3 funnel below the shelf | 16 mm notch; wider overlap check | The notch covers the 14 mm funnel. About 1.5 mm of board remains between it and the dowel holes | **Closed** |
| P3-5 manual mode, remainder | Carried by the round-2 IDs | See R2-P2-3 and R2-P3-1 | **Closed** |

**Correction to my round 2.** I closed P3-2 because I took a board turned round to lie level on the dowels, above the beams. That was wrong. It tilts, and its low end breaks both beams, as the safety review showed. The height feelers now reject it: I calculate 3.17 mm at the near feeler, where 1.0 to 2.6 is allowed.

## Changed-range analysis

**Runs walked through the tables**

| Run | `robot` | `manual` |
|---|---|---|
| Good | `empty` - `loaded` - start 201 - `testing` - result stored - `releasing` - clamp opens - `pass` - `empty`. No row gives `fault` | The same, with the lid closed first, the lever in step 8, and the lid opened in `releasing`. No row gives `fault` |
| Failed | A failed step goes to step 10, then `releasing` and `fail` | The same |
| Golden, when due | `purpose: golden` is accepted; the MAC is compared; a pass clears the reason. See R3-P3-1 for the skipped step 8 | Start held for 3 s. A batch must be set. The next press is `production` again |

**Changed parts**
- **Plungers.** 20 springs of 120 g give 23.5 N, as stated. They stand under the clamp's place on the can, so they do not add to the bending between the supports.
- **Feelers.** They separate a level, a seated and a turned board. How they are read is not in the block list (R3-P3-2).
- **Voltage reference.** 4.096 V divided by 3 is 1.37 V, inside the converter's range. It tests both converter and dividers, and does not depend on the supply.
- **Golden board.** Its limits no longer depend on a fixed supply. Its first enrolment is not described (R3-P3-3).
- **Reasons table.** Consistent with the reply table, except for the closed lid (R3-P3-4).
- **`/batch`.** Set only in `empty`, shown, and not used in `robot` mode. A stale release cannot survive a restart.
- **Clearing.** A plug left in no longer blocks "clear". The button is required where a hand may be inside.

## 0. Evidence base

**Read**
- The whole revised object, lines 1 to 468.
- `WyredTestJigDesign-RemPlan-2.md`.
- The findings and risks of the round-2 safety report.
- My round-1 and round-2 evidence, carried forward. I read the full new text instead of the diff.

**Data checked**
- Bottom tracks, vias and through-holes of both saved layouts near the plungers at (7.9, 40) and (17.5, 40) and the feelers at (7.9, 9.5) and (17.5, 42).
- USB shell legs from the generated scenes. Those scenes are older than the layouts, but the socket has not moved.

**Calculations**

| Item | Document | Mine |
|---|---|---|
| Force | 24 N | 20 x 0.12 kg x 9.81 = 23.5 N |
| Turned board, near feeler / at y 40 | 3.2 / about 1.8 mm | 3.17 / 1.8 mm |
| Turned board, header pin ends above the jig board | beams broken | 6.4 mm at one end, 4.7 mm at the other: broken |
| Diode's share in step 5 | about 1 mV | 0.77 mV at 50 mA |
| 10 Ω pin, 5V / 3V3 | 14 / 10 mV | 14.4 / 10 mV |
| VBUS in step 2 | 0.83% | 0.56 - 0.07 + 0.34 = 0.83% |
| 3V3 acceptance limits | 3.16 to 3.44 V | 3.153 to 3.445 V, so the stated limits are inside |
| Notch to dowel hole | - | about 1.5 mm |

**Not verified:** the spring pin's force and current, the INA226 datasheet, the feeler and reference parts (none is named), and the module's centre of mass. The document marks the last as an estimate. No builds or tests were run.

## Problem, requirement provenance, and scope

- **Requested outcome:** unchanged. A1 to A7 trace to the operator's words of 27 December 2026.
- **Additions this round:** the reference, feelers, plungers, two buttons and the mode switch, `releasing`, the reasons table and `/batch`. Each answers a round-2 finding, except the plungers. The remediation plan discloses those separately and gives the reason.
- **Necessity.** The feelers and plungers belong together: a board that tips would be rejected as wrongly placed. The reference replaces a golden-board check that could not judge the converter.
- **Authorised components.** All additions are in the jig board, bracket or tester firmware. The ESP32 boards, AnchorSCAD and Espressif's libraries stay unchanged.
- **New demand outside the jig.** Each release's final program must report its version and type by serial. The document states this openly in section 9. It needs the operator's agreement when that program is specified, but does not block this design.
- **A5 in robot mode.** Until the plug has a drive, VBUS under load is not measured. Section 11, choice 3, leaves that to the operator.
- **Conclusion:** no unauthorised expansion, no unsupported prerequisite, and no blocking evidence gap.

## 1. Findings

### [R3-P3-1] It is unclear whether a golden run with step 8 skipped counts
- **Classification:** not architectural; wording.
- **Location:** section 6, line 238 ("It has not passed all steps"), against section 7, lines 249 and 295.
- **Violated invariant:** each condition for testing must have one meaning in each mode.
- **Sequence:** In `robot` mode without a plug drive, step 8 is always skipped. Section 6 refuses to test unless the golden board "passed all steps". The reasons table asks only for "a golden run that passes". Read strictly, section 6 never lets such a jig test. Read loosely, the plug path is never checked, and nothing says so.
- **Impact:** bounded. A firmware author must guess, and one guess stops the robot configuration that section 11 recommends for the start.
- **Correction:** Say "all steps that this mode performs", and record in the golden result that step 8 was not tested.
- **Closure test:** a robot-mode jig without a plug drive becomes ready after a golden run, and the result shows the skipped step.

### [R3-P3-2] The height feelers have no reading circuit in the block list
- **Classification:** not architectural; a missing block.
- **Location:** section 7, line 260 ("read to 0.2 mm"), against section 5, lines 136 to 154.
- **Violated invariant:** each function must have a listed block.
- **Reproduction:** Two feelers must give a height with limits at 0.3, 1.0 and 2.6 mm. The sensors are assigned to the port expanders, which read only on or off. All four ADS1115 inputs are used for the rails and the sense ground. No other converter or position sensor is listed.
- **Impact:** bounded. The schematic author must add a circuit that the design does not mention. If switches are used instead, the limits need several per feeler.
- **Correction:** Name the sensing principle and where it is read. The S3's own converter may be enough for 0.2 mm. Include its zero in the calibration, and what a free feeler reads.
- **Closure test:** each feeler maps to a sensor, an input and three thresholds, with an error of 0.2 mm or less.

### [R3-P3-3] The first calibration and the first golden values have no way to be measured
- **Classification:** not architectural. This is a SURFACE finding.
- **Location:** section 6, lines 236 to 242; section 7, lines 360 and 383.
- **Violated invariant:** the first-day path must be complete.
- **Sequence:** `PUT /calibration` stores the meter comparison, the reference readings and each golden board's values. No call or control makes the jig take a reading for these. A golden run needs a valid calibration and a stored MAC, and "fails on any other board". A production run is blocked while the golden board is due. So the jig cannot measure the values that its first golden run must match.
- **Impact:** bounded. The values can be taken with outside tools and typed in, but the document does not say so. Values taken elsewhere may not match the jig's load conditions.
- **Correction:** Add a measuring operation with the right `maintain`, allowed without calibration, or a third purpose such as `enrol`. State that it never gives a production `pass`.
- **Closure test:** walk from a blank jig to the first golden pass using only listed calls, the meter and one board.

### [R3-P3-4] An empty jig with its lid closed is both "not ready" and a `fault`
- **Classification:** not architectural; two tables disagree.
- **Location:** section 7, line 302 ("Lid closed, no board"), against lines 259, 266, 271 and 274.
- **Violated invariant:** each situation must give exactly one state.
- **Sequence:** The nest sensor sees "anything at all above the guide board, up to 20 mm". A closed lid brings its pads to the height of a clamped board's parts, about 5 mm above the guide board. The nest then reads "yes" while the feelers are free. That matches "Tilted, or not on the dowels", which becomes a `fault` after 5 s. The reasons table expects the jig to stay not ready and ask for the lid to be opened.
- **Impact:** bounded. Closing the lid on an empty jig may raise a misleading fault that needs Clear. The reference check also needs an empty nest and does not run meanwhile.
- **Correction:** Add the row "lid closed, beams none, feelers free: `empty`, not ready", or place the nest sensor so that it cannot see the lid.
- **Closure test:** the sensor table has a row for a closed lid without a board, and it gives one state.

## 2. Invariant analysis

Attacks that failed:

- **A good result turned into an abort.** The result is stored before the clamp moves, and every later fault keeps it.
- **An aborted run shown as passed.** Stop, sensor loss, power loss and storage failure all lead to `fault`. None reaches `releasing` without a stored result.
- **A golden board used as a product, or the reverse.** The MAC comparison fails both cases.
- **A stale batch.** It is lost at a restart, set only in `empty`, and shown before Start.
- **A start in the wrong mode.** `POST /runs` in `manual` gives 409. The order of the reply table is unambiguous.
- **A slow gripper or hand.** The time for a wrong reading starts only when the robot is clear, or 5 s after the last change in `manual`.
- **Upside down, turned, tilted, stacked.** Each is stopped before a feed is on. All but the stack are stopped before the clamp moves.
- **Feeler places.** Both lie on the bare back of both boards, clear of the pads, headers and USB shell legs.
- **Notch.** It does not reach the slots or the dowel holes.
- **Step 2 readings.** They count only after the contact checks of steps 5 and 6, and all three steps are in every complete run.
- **Error budget.** It allows a 10 Ω pin, while the check rejects from about 5 Ω, so it is on the safe side.
- **Traceability.** Release, source stamp, MAC, program hashes, limits and reading marks remain in every result (R31).

## 3. Risks and next action

**Residual risks, below the finding bar**
- The plungers press on solder mask, not on bare laminate. On the S31 the one at (17.5, 40) is 0.4 mm from the edge of the serial RX track. Use blunt or plastic tips, and join them to nothing.
- That plunger and the far feeler are only 2 mm apart. With a 1.3 mm spring pin head there is little room for the feeler.
- The reference puts 4.096 V on the bare 3V3 spring pin while the nest is empty. Switch it off as soon as the nest sensor sees anything, limit its current, and confirm that it is off before `loaded`.
- After a restart, manual work needs the network once, because the batch is lost.
- The test program must hold a steady 50 mA with the radio off. If a module draws less, the diode's share grows only slightly, and the check still works.
- The spring pin, the force on the can and the plug's size remain open, as section 10 says.

**Next action:** accept the design on this axis. The four P3 items are short text changes and can be made before the schematic starts. They need no further review round here. The operator's four choices in section 11 are the next decision.
