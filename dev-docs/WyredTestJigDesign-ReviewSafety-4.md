# WyredTestJigDesign — SAFETY-AXIS REVIEW, ROUND 4

**Review object:** `dev-docs/WyredTestJigDesign.md`, sha256 `133c9f68cbe3e681b346e1870492ea0dd926d33c066d990a945a91488d5c42df`, DRAFT, fifth version, 27 December 2026. With it, `dev-docs/WyredTestJigDesign-RemPlan-3.md`, sha256 `76d8a38903a7c35c471f1f6361d6edd899fcb6f407517ebf7099e01e4bfc4471`
**Baseline:** workspace `/Volumes/projects/limbo/wyred-wz`, root HEAD `d677100b8cd9c7c5d5f5c12664069e737719fa2a`. Both documents are uncommitted and were read from the working tree. HEAD and both hashes were the same at the start and the end.
**Date:** 27 December 2026
**Axis:** Safety: what the text permits to go wrong. Independent, adversarial, read-only. This is the only review of this round, so it also covers the consistency of the changed text and the four R3-P3 items. Filed verbatim by the lane owner.

**Verdict: NO-GO** — both round-3 blockers are closed, but the new commissioning text has two P2 defects: a jig that fails three enrolment runs cannot get out, and the feeler gauges cannot be measured in the only state that permits it. Two P3 findings do not block. None is architectural, and none can harm a board. I pre-commit to GO on a revision that resolves P2-17 and P2-18 as specified.

---

## Prior-finding closure table

| ID | Disposition claimed | Verified on the new text | Status |
|---|---|---|---|
| P2-15 reference on the pins | Changeover relay in each measuring line | The reference and the pin are the two ends of one changeover contact, so no program can join them. With the reference on, a board that arrives touches open pins. The test source gives 0.2 V and at most 2 mA. The section 5 rule is corrected | **Closed** |
| P2-16 open pin blamed on the board | Open pins found in step 1; VBUS by the plug, or a combined reason; stop after three | Open GND, 5V and 3V3 pins give `contact` in step 1. A missing regulator gives a board fault. An open VBUS pin no longer blames the parts. The remaining limit is judged below | **Closed**, with P3-8 and P3-9 |
| R3-P3-1 golden run without step 8 | "All steps that this mode performs" | One meaning in each mode, and the skipped step is in the result | **Closed** |
| R3-P3-2 feelers without a circuit | Hall sensors on two S3 inputs | Sensor, input and thresholds are given, with "free" above 4.5 mm. Setting them on gauges fails for another reason: P2-18 | **Closed** |
| R3-P3-3 first values | `measure` and `enrol` | The rail values have a route. The feeler values do not (P2-18), and a failed enrolment can block the jig (P2-17) | **Open in part,** carried by P2-17 and P2-18 |
| R3-P3-4 closed lid | Own row | `empty`, not ready, "open the lid". It still also matches the "Tilted" row; see section 3 | **Closed** |

**The disclosed limit of P2-16 is acceptable.** I checked it in the sources, not in the plan:

- `_usb_c` in `lib_board.py` puts only the socket, two resistors on the CC lines and three surge diodes at the port. `_diode_feed` adds only the diode. The first capacitor, 10 µF, comes after the diode, in `_buck`.
- Both board files use the same `RadioBoard`. In both saved layouts, VBUS joins exactly D1 (feed diode), D3 (surge diode), J1 (socket) and TP1 (pad). There is no capacitor.
- With an open VBUS pin or a missing D1, the pads therefore show the same thing under the listed positive tests. "Cannot be told apart from the pads" is slightly too strong: a small negative test voltage might find the surge diode. That is an option, not a need.
- A board without its diode cannot pass. It is reported as `VBUS contact or diode`, which is true, and a run of such failures stops the jig. My round-3 remedy allowed a combined reason. I withdraw the stricter sentence in its closure test.

## Changed-range analysis

| Changed part | Attack | Result |
|---|---|---|
| Relays | Reference meeting a pin; stuck contact; contact resistance | Sound. Stuck at the pin fails the reference check, and stuck at the reference reads about 4.1 V in step 1. The relay contact is inside every contact check |
| Test source and its place | Current into a board; discharge | At most 2 mA. The discharge limits a charged 5 V line to 50 mA |
| Open-pin timing | Recalculated with the divider and with worn pins | 27%, 47% and 7% reproduce. The 70% limit is unclear and too loose: P3-8 |
| VBUS check by the plug | Step 2 against the event table | The tables call it a fault: P3-9 |
| `board judged: no` | A good board treated as bad | The result is honest. The robot still sees `fail`; see section 3 |
| Three in a row | A bad batch; a bad pin; a new jig | Works in production. On a new jig there is no way out: P2-17 |
| `enrol` | Used as a pass; started by the wrong client | Never gives `pass`, and needs the right `maintain` |
| `/calibration/measure` | Each part of the first setup | Rails work. Gauges are refused: P2-18 |
| Closed-lid and stuck-feeler rows | Overlap, power | No case can power a board. Both leave the jig not ready |
| Far feeler at y 36 | Turned board | Reads about 2.0 mm, and the near one 3.2 mm: still `fault` |

## 0. Evidence base

**Read this round**
- The design, lines 72 to 123 and 124 to the end.
- `WyredTestJigDesign-RemPlan-3.md`, and the changed lines of the supplied diff.
- The findings, analysis and risks of the round-3 consistency report.

**Board sources:** the nets VBUS, VSYS and +3V3 were extracted again from both saved layouts. `lib_board.py`, `esp32_c5_board.py` and `esp32_s31_board.py` are as I read them in round 1. The tuple does not list these files, and I did not hash them this round.

**Calculated (read-only Python)**
- The open-pin reading after 3 ms for pins of 0 to 2.5 kΩ, with the 15 kΩ divider included.
- The same reading for a shorted 3V3 line.

**Not verified:** relay parts (none is named), the surge diode's datasheet (the search returned nothing usable), the capacitors' value at 0.2 V, and the items in section 10. No build or test was run.

## Problem, requirement provenance, and scope

- **Authority:** the coordinator reports the operator's approval of 27 December 2026: "Yes, fix the two blockers and the smaller points". The changes stay within that.
- **Added:** three relays, a second value for the test source, two Hall sensors, the purpose `enrol`, one measuring call and a stop after three failures. Each traces to P2-15, P2-16 or an R3-P3 item.
- **Components:** the jig board, bracket and tester firmware only. The ESP32 boards, AnchorSCAD and Espressif's libraries are untouched. In particular, no capacitor is demanded on VBUS, which would have changed the boards.
- **Alternatives:** the findings below need text only.
- **Conclusion:** no unauthorized expansion and no unsupported prerequisite.

## 1. Findings

### [P2-17] Three failed enrolment runs lock a jig that has no golden board
- **Location:** section 7, reasons table, rows "Golden board due ... or none enrolled" and "Three runs in a row failed", with the sentence on `enrol` below it; event table, row "Stop command, or Clear pressed".
- **Violated invariant:** every "not ready" reason must have a way out.
- **Sequence:**
  1. A new jig has no golden board. The maintainer runs a chosen board with the purpose `enrol`.
  2. The run fails three times in the same step. This is likely at first use, because several limits are still to be set from the first boards (sections 9 and 10).
  3. "Three runs in a row" now blocks `production`. An `enrol` run "is blocked by the same reasons as `production`", with one exception that does not apply here.
  4. The way out ends with "a golden run that passes". A golden run is blocked, because none is enrolled.
  5. The way out also needs "press Clear at the jig". In `empty` and `loaded`, the event table gives Clear no effect.
- **Impact:** the jig cannot be commissioned after three failures. The text does not say whether a restart or an update resets the count, so people would find their own way round it.
- **Root cause class:** not architectural.
- **Remedy:** let the three-in-a-row reason not block `enrol`, or let Clear at the jig release `enrol` without a golden run. Give Clear its effect in `empty` and `loaded`. Say that the count survives a restart, and whether the golden run must be of the same type.
- **Closure test:** from a blank jig, fail three `enrol` runs, press Clear, and enrol a good board. Then fail three production runs: only the golden run releases production.
- **Type:** new, in changed text.

### [P2-18] The feelers cannot be measured on their gauges, because a gauge in the nest is a `fault`
- **Location:** section 6, "A new jig", step 1 ("The feelers are read on gauges of 0, 1.8 and 3.2 mm"); section 7, `POST /calibration/measure` ("Only in `empty`") and the sensor table.
- **Violated invariant:** each step of the first setup must be possible in the state that permits it.
- **Sequence:**
  1. The maintainer lays a gauge on the guide board, under both feelers. The nest sensor sees "anything at all above the guide board".
  2. The beams read none, the nest yes, and the feelers are not free. With the clamp open, that is the row "Upside down", or "Tilted": `fault` after 5 s.
  3. `POST /calibration/measure` works only in `empty`, so it is refused. So is `PUT /calibration`.
  4. Clearing the fault does not help while the gauge is there. Without the gauge there is nothing to measure.
- **Impact:** the feeler limits of 0.3, 1.0 and 2.6 mm cannot be set as described. They are what rejects a turned board and permits power, so an improvised value matters. The yearly calibration has the same problem.
- **Root cause class:** not architectural.
- **Remedy:** add a `service` state, entered only by a control at the jig while the nest is empty. In it the feeds and drives are off, no test can start, and the board sensors are shown but not judged. Permit measuring and storing the calibration there. Otherwise, name an exception for the gauges with the same limits.
- **Closure test:** walk through step 1 on paper with each gauge and with the bench supply attached. Each reading is accepted, no feed or drive can switch on, and leaving the state needs an empty nest.
- **Type:** new, in changed text; the remaining part of R3-P3-3.

### [P3-8] The limit of the open-pin test is not defined clearly, and lets bad contacts through
- **Location:** section 6, contact table, "5V and 3V3 open": "Below 70% of the final value"; section 9, "0 V on 3V3 in step 2".
- **Violated invariant:** a check must have one meaning, and must separate the cases it names.
- **Sequence:**
  - **Which final value?** If it is the line's own later value, a 3V3 line with a 19 Ω short reaches 97% of it within 3 ms, and one with a 5 Ω short 100%. The board is then reported as `contact`, `board judged: no`, instead of shorted. If it is the value of an open line, the same boards read below 2% and go on to the short test, as intended.
  - **How bad may a contact be?** One limit serves both lines, although a good 3V3 line reads 7%. A 3V3 pin of 1 kΩ, for example with flux on it, reads 53% and passes. In step 2 it lowers 3.31 V to 3.10 V, below the 3.16 V limit, and the regulator is blamed. Step 5, which would find the contact, is not reached.
- **Impact:** bounded. A shorted board cannot pass or get power, and the jig stops after three such failures. The reported reason is wrong.
- **Root cause class:** not architectural.
- **Remedy:** state the limit as a share of the open-line value of about 0.19 V. Give each line its own limit, for example 25% for 3V3. For 5V, choose the limit from the first boards, and name a low rail in step 2 "contact or regulator" wherever the test cannot exclude the pin.
- **Closure test:** a table with 0 Ω, 300 Ω, 1 kΩ and open pins, and with 5 and 19 Ω shorts, gives the right reason for each line.
- **Type:** new, in changed text.

### [P3-9] Using the plug to judge an open VBUS pin is a fault by the event table
- **Location:** section 6, "the jig then feeds the board by the plug"; section 7, event "Plug not back: allowed in step 8 only; else `fault`, run aborted", and the `manual` mode text; section 9, step 2 (feed "pad, 100 mA").
- **Violated invariant:** the tables and the text must give one result.
- **Sequence:** step 2 finds almost no current and 0 V on 5V. Section 6 moves the plug in. The event table allows that only in step 8, so the run is aborted and the state is `fault`. The result `contact`, which the remediation plan's table promises, is never stored. In `manual`, the lever is requested only in step 8.
- **Impact:** bounded and on the safe side. No board is blamed or harmed, but the diagnosis is lost, and an aborted run may not count towards the three.
- **Root cause class:** not architectural.
- **Remedy:** allow "plug not back" in step 8 and in the VBUS check of step 2. Give that check a row in section 9, with feed off, plug in, feed by the plug at 100 mA with EN low, feed off, plug back. Extend the lever request to it.
- **Closure test:** with the VBUS pin open and the plug usable, a good board goes through all tables to `fail`, reason `contact`. With D1 missing, it gets a board fault.
- **Type:** new, in changed text.

## 2. Invariant analysis

Attacks that failed:

- **Reference on a board.** A welded relay contact cannot close the other side of the same changeover. No path was found.
- **A board arriving during the reference check.** It touches open pins, and the measuring lines return only afterwards.
- **An open pin on a good board.** Either GND, 5V or 3V3 is found in step 1, before power.
- **A lost capacitor.** Half of the 10 µF still gives 47%. A missing one is disclosed as looking like an open pin.
- **A shorted board getting full power.** Step 1 still fails it below 20 Ω, whatever reason is shown.
- **A whole batch sent to the fail tray by one pin.** The jig stops after three.
- **`enrol` as a back door to `pass`.** It shows `enrolled`, needs the right `maintain`, and must be confirmed separately.
- **Golden and production boards exchanged.** The MAC check still fails both.
- **Turned board with the moved feeler.** The near feeler alone rejects it.
- **Upside-down board under a closed lid.** A feeler that touches it does not read "free", so it is a fault or at least not ready. Nothing is powered.
- **±1% budget.** Unchanged. The relay contact is in series with the measuring pin and is judged with it.

## 3. Risks and next action

Residual risks below the finding bar:

- A closed lid on an empty jig matches both its own row and "Tilted: any / yes / not both resting". Say that the first matching row counts.
- The robot sees `fail` for a run with `board judged: no`. Its program must read that field, or good boards land in the fail tray.
- A relay stuck at the reference is called a fault of the jig, but the event table has no row for it.
- `releasing` leads to "`pass` or `fail`", without `enrolled`. The row for `PUT /batch` does not mention `enrol` or the right it needs.
- The bench supply's test loops must be placed where the nest sensor does not see the clips.
- Name a relay whose contacts suit 0.3 mA and break before they make, as the text requires.
- The spring pin, the feed switch, the centre of mass, the force on the can and the plug's size remain open, as section 10 says.

**Next action:** correct P2-17 and P2-18, which are text changes to sections 6 and 7, preferably together with P3-8 and P3-9. A check can be limited to one walk from a blank jig to the first production board, including three failed enrolments and the gauges. The circuit and the mechanics have no open blocking finding on this axis.
