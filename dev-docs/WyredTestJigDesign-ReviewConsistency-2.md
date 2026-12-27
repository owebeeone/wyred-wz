# WyredTestJigDesign — CONSISTENCY-AXIS REVIEW, ROUND 2

**Review object:** `dev-docs/WyredTestJigDesign.md`, sha256 `fea7d63265ccefc1e3344354db6ae997c891204881e2fac20065e690058e0618`, DRAFT, design only, third version, 27 December 2026
**Baseline:** root HEAD `d677100b8cd9c7c5d5f5c12664069e737719fa2a`. Remediation plan `dev-docs/WyredTestJigDesign-RemPlan.md`, sha256 `7cd36c5ce4e029a25133e2dcb6a2b764bbaf67fb73750bf14515e648c4b5634a`. The files are uncommitted and were read from the working tree. HEAD and both hashes matched at the start and at the end. The three board evidence files still had their round-1 hashes at the start.
**Date:** 27 December 2026
**Axis:** Consistency: the document against itself, its controlling documents and the board sources, plus the SURFACE section. Independent, adversarial, read-only. The other axis runs in parallel; I have not seen its round-2 report. Filed verbatim by the lane owner.

**Verdict: NO-GO** — five new P2 findings block; three new P3 findings do not. None is architectural. All seven round-1 P2 counterexamples are closed. The new blockers are in the added state tables, interface and contact check, and each has a short text remedy. I pre-commit to GO on a revision that resolves R2-P2-1, R2-P2-2, R2-P2-3, R2-P2-4 and R2-P2-5 as specified.

---

## Prior-finding closure table

| ID | Disposition claimed | Verified on the new text | Status |
|---|---|---|---|
| P2-1 `loaded` unreachable | Separate "resting" and "seated" sensors | A resting board is 1.8 mm up. Its pin ends are then 4.86 mm above the jig board and break the 6 mm beams, while the seat switches stay open. `loaded` is reachable before clamping, and a released board never reads as `empty` | **Closed** |
| P2-2 no circuit for step 1 | Test source, 0.2 V behind 100 Ω, on all three rails | 20 Ω gives 0.2 x 20/120 = 33 mV; an open rail gives about 0.2 V. The rule against driving an unpowered board now has the exception | **Closed** |
| P2-3 VBUS under load | Table of valid rails by step | The pad reading under load is marked indicative; step 8 gives a valid one. The skipped case is stored as "not measured" | **Closed** |
| P2-4 power block | Two exclusive feeds, two limits, EN low at 100 mA | Section 5 and the feed column of section 9 agree. TI gives 75 mA to 1.7 A and reverse-voltage protection for the TPS2553 | **Closed** |
| P2-5 plug not in the sequence | Plug switches; "plug back" wired; robot and lever exclude each other | The robot cycle ends with the plug back before "safe to enter". Without a drive, step 8 is skipped and recorded. The manual order has a new defect, R2-P2-3 | **Closed** |
| P2-6 two starts | Only the start command or button starts a test | One trigger per mode, a reply table and a loading number. The table's effect on golden runs is a new defect, R2-P2-2 | **Closed** |
| P2-7 board release | Release and source stamp in every result | The release comes with the start and the stamp from its package. Parts batches are named as a separate record | **Closed** |
| P3-1 clamp anchor | Overlap of both cans, y 42.4 | (37.6 + 47.2)/2 = 42.4, on both cans | **Closed** |
| P3-2 one way only | Claim corrected; sensors reject | Upside down, the header pins point up and break no beam. Turned round, the board stops on the dowels about 3.5 mm up, above the beam's 2.94 mm limit | **Closed** |
| P3-3 missing calls | Confirm, list, stop, clear, packages, calibration, firmware, reasons, silent time | All present. The gap that remains is R2-P2-4 | **Closed** |
| P3-4 coverage claims | Light claims only the signal; JTAG pads tested | Step 5 and "Not covered" now agree | **Closed** |
| P3-5 manual mode | Two modes; manual is the default | The lid switch and the "robot clear" substitute are defined. The order of actions fails: R2-P2-3 and R2-P3-1 | **Partly closed**; the rest is carried by the new IDs |

## Changed-range analysis

- **Section 3.** The order of contact is new. All its heights follow from the section 4 stack.
- **Section 4.** The board now rests on the guide board by its bare back. Every height is consistent. The change also brings the USB plug closer to the shelf (R2-P3-3).
- **Section 5.** New feeds, interlock, test source, switched load, expanders and surge protection. They match the uses in sections 6, 7 and 9.
- **Section 6.** The ground is now a fourth measured input, which removes the divider current from the sense pin. The error budget reproduces. One contact check does not work as written (R2-P2-5).
- **Section 7.** Mostly new. The abnormal cases are well covered. Four of the five blockers are here, and all concern the normal path: finishing, golden runs, manual order and manual settings.
- **Section 8.** The clamp anchor is corrected, and the overlap check covers four orientations.
- **Section 9.** Step 10 is new, and each step names its feed. It is consistent with sections 5 and 6.
- **Remediation plan.** It maps every one of my findings. It also discloses the change of stack that no finding asked for.

## 0. Evidence base

**Read in full this round**
- The revised object, lines 1 to 407.
- `WyredTestJigDesign-RemPlan.md`.
- The round-1 safety report. My own round-1 report and evidence were carried forward.

The diff file's size was checked, but I read the whole new text instead of the diff.

**Datasheet searches**
- TLV62569: power-save mode, 35 µA quiescent current.
- B5819W: forward voltage is listed only at 1 A and 3 A.
- ESP32-C5-WROOM-1: 0.002 mA with CHIP_PU low.
- TI's TPS2553 product page.

**Calculations**

| Item | Document | Mine |
|---|---|---|
| Board's back above the jig board | 11.6 mm | 10 + 1.6 = 11.6 |
| Pin tip at rest; compression | 13.4; 1.8 mm | 16.5 - 1.5 - 1.6 = 13.4; 1.8 |
| Free space under header pins | 3.1 mm | 11.6 - 8.54 = 3.06 |
| Slot clearance, pins and plastic | 1.4 and 0.48 mm | 1.43 and 0.48 |
| Header beam limit | less than 3 mm up | 2.94 mm |
| Worst radial play | - | 0.143 mm, and 0.52 mm of twist at the far pad |
| Simulation, half and 999 of 1,000 | 0.13 and 0.43 mm | 0.12 and 0.40 mm, with my assumed distributions |
| Error total, 3.3 V | 0.57% | 0.565% |
| VBUS in step 2 | 0.76% | 10 mA x 1.3 Ω = 13 mV = 0.26%; about 0.75% |
| 3V3 acceptance limits | 3.16 to 3.45 V | 3.153 to 3.445 V |

**Not verified:** the spring pin's 120 g and current rating, the INA226 datasheet, and TPS2553 accuracy at 100 mA. No builds or tests were run.

## Problem, requirement provenance, and scope

- **Requested outcome:** unchanged from round 1. A1 to A7 still trace to the operator's words.
- **Additions.** The interlock, sensors, contact checks, signed packages, certificates and event table each trace to a round-1 finding. They stay within the authorised components: the jig board, bracket, part records and firmware.
- **Prerequisites.** No change to the boards, AnchorSCAD or Espressif's libraries is required. No tool or infrastructure work is made a condition.
- **Size of the additions.** Certificates with two rights, signed packages and two firmware versions are the heaviest part. They answer the safety finding on program loading. The operator can reduce them, but I do not find them unauthorised.
- **A5 in robot mode.** Until the plug has a drive, VBUS under load is not measured. The 5V header rail still is. Section 11, choice 3, puts this to the operator openly.
- **Conclusion:** no scope blocker and no evidence gap that prevents this conclusion.

## 1. Findings

### [R2-P2-1] The normal end of a run is defined as a fault
- **Classification:** not architectural; an error in the state tables.
- **Location:** section 7, States, line 264; event table, line 276; section 9, step 10.
- **Violated invariant:** a good run must be able to reach `pass`.
- **Sequence:** `pass` is entered only after the result is stored, the feeds are off, the plug is back and the clamp is open. Until then the state is `testing`. Opening the clamp in step 10 therefore happens in `testing`, and the event table says "Clamp or seat switch opens" in `testing` gives "`fault`, run aborted". The seat switches also open as the board rises 1.8 mm. The plug row has an exception for step 8, but this row has none for step 10.
- **Impact:** built from the tables, every run ends in `fault`, in both modes. A result already stored as passed is then also called aborted.
- **Correction:** Add a state such as `releasing` between the stored result and `pass` or `fail`, or limit the row to "before step 10". Say that after the result is stored, a clamp that opens is expected, and one that does not open in time gives `fault` with the result kept.
- **Closure test:** walk a good run and a failed run through both tables. Each reaches `pass` or `fail`. A clamp opened in step 5 still gives `fault`.

### [R2-P2-2] A golden run is refused because a golden run is due
- **Classification:** not architectural; an error in the interface rules.
- **Location:** section 7, lines 255 to 257 and 311; section 6, lines 213 to 215.
- **Violated invariant:** every reason for not being ready must have a way out.
- **Sequence:** After each restart, update, 8 hours or 200 boards, "golden board due" makes `ready` false. The reply table gives 409 for "`loaded`, not ready", with no exception for `purpose: golden`. The golden run is the only thing that clears the reason, and it is refused.
- **Impact:** the jig can never start testing after its first power-on.
- **Correction:** State which reasons block which purpose. A golden run must be allowed when the only reason is "golden board due". Calibration, package and storage reasons may still block it. Show the same rule for the Start button.
- **Closure test:** a table of each reason against `production` and `golden`. From a restart, both types' golden runs start and `ready` becomes true.

### [R2-P2-3] The manual order moves the plug before Start, which the event table treats as a fault
- **Classification:** not architectural; an error of sequence.
- **Location:** section 7, lines 219 and 220, against line 277 and section 9, step 8.
- **Violated invariant:** the default mode must work when a person follows the instructions.
- **Sequence:** The text says a person "closes a hinged lid, moves the plug by a lever, and presses Start". The board is then in `loaded`, where "Plug not back" gives `fault`. The plug belongs in step 8, with the feed off. Nothing tells the person when to move the lever in or back, and no waiting time is given.
- **Impact:** the first manual test ends in `fault` before it starts. If the lever is instead moved at a moment the person guesses, the run is aborted.
- **Correction:** Write the order as: place, close the lid, press Start. In step 8 the LCD asks for the lever in, then back, each with a stated time limit. The feed switches only after the plug switch confirms the position.
- **Closure test:** a manual cycle from `empty` to `empty`, following only the text, passes every row of the event table.

### [R2-P2-4] Manual mode has no way to receive the settings that a start requires
- **Classification:** not architectural; a missing interface call. This is a SURFACE finding.
- **Location:** section 7, lines 291 and 292 and the call table, lines 294 to 305.
- **Violated invariant:** every required input must have a documented route.
- **Sequence:** Every start needs the expected type, the release and the purpose. In `manual`, the button "uses the batch settings last sent". No call sends batch settings. `POST /runs` carries those values, but line 291 says the command starts tests in `robot` mode, and the button does so in `manual`. A new jig, whose default mode is `manual`, therefore has nothing to use. A golden run cannot be chosen at the button either. The text does not say what the button does without settings, or whether they survive a restart.
- **Impact:** the first-day walkthrough stops at the first Start. If stale settings are reused, the release stored in the result may be wrong, which breaks R31.
- **Correction:** Add `GET` and `PUT /batch` with type, release and purpose. State its default (none, so "not ready"), whether it survives a restart, and that the LCD shows it before Start. Say how a golden run is selected at the jig.
- **Closure test:** a first-day walkthrough in manual mode, from an empty jig to one golden run and one production run, using only listed calls and controls.

### [R2-P2-5] The contact check of the 5V pin fails a good contact
- **Classification:** not architectural; one check needs another method.
- **Location:** section 6, line 209 (5V, 3V3: switch on the 3.3 kΩ load; limit 10 Ω); section 5, line 139.
- **Violated invariant:** a check must tell a bad contact from a good one.
- **Reproduction:**
  - The 5V pad comes after the feed diode. In step 2, EN is low, so the board draws very little there. I estimate 0.6 to 1.4 mA in all, depending on the power light.
  - The 3.3 kΩ load adds about 1.44 mA. A 10 Ω pin would lose 14.4 mV.
  - The diode's own drop also rises, by about n·kT/q·ln(I2/I1). That is about 19 to 33 mV with a perfect pin.
  - The reading of a perfect contact therefore falls by more than the limit allows.
- **Limits of this evidence:** it is a calculation from the ideal diode law. The datasheet lists forward voltage only at 1 A and 3 A.
- **Impact:** good boards are reported as `contact` in step 2. If the limit is loosened to avoid that, a 10 Ω pin is no longer found.
- **Correction:** Check the 5V pin differently. For example, use the step 1 test source and the switched load without power. Alternatively, repeat the check in step 6, where the board draws far more, so 1.4 mA hardly changes the diode's drop; there the average must hide the radio's changes. For 3V3, check that the regulator's change in power-save mode is well below the 10 mV limit.
- **Closure test:** a table of the expected change with 0.1 Ω and with 10 Ω for each pin, including the diode and regulator. The two cases must be clearly apart.

### [R2-P3-1] A person in manual mode cannot clear a fault at the jig, and sees the result only after opening the lid
- **Classification:** not architectural. SURFACE finding.
- **Location:** section 7, lines 264, 265 and 302.
- **Violated invariant:** the manual mode must be usable at the jig, also when Wi-Fi is lost.
- **Sequence:** "clear" exists only as an HTTPS call. The Start button is the only control named. When Wi-Fi is lost, line 283 lets manual work go on, but the first fault stops it. Also, `pass` and `fail` need "clamp open", so after the test the jig stays in `testing` until the person opens the lid. Nothing asks the person to do so.
- **Impact:** bench work stops without a network, and the person waits for a light that does not come.
- **Correction:** Add a Clear control at the jig. In manual mode, show the verdict and "open the lid" as soon as the result is stored.
- **Closure test:** with Wi-Fi off, a person runs a good board, causes a fault, clears it and runs another.

### [R2-P3-2] The sensors do not detect two stacked boards before clamping, as the table claims
- **Classification:** not architectural.
- **Location:** section 7, line 239.
- **Violated invariant:** each situation must give the listed readings.
- **Sequence:** The table says two boards give "not both" header beams. The lower board rests normally and breaks both beams. The nest sensor reads "yes" and the seat switches are open. This is the same as one resting board, so the state is `loaded`.
- **Impact:** the clamp may close on two boards. The 40 N limit reduces the harm but does not reject the case.
- **Correction:** Remove "two boards" from the row. Name what finds them: a height sensor, or the "clamp closed" switch failing to act in time because the stack is too high.
- **Closure test:** the listed readings for two boards differ from those for one, before any feed is switched on.

### [R2-P3-3] The lower stack puts the USB funnel below the top of the shelf
- **Classification:** not architectural; a local cut-out.
- **Location:** section 4 (new stack) against section 10, line 396 (funnel 14 x 8 mm) and section 8.
- **Violated invariant:** the plug must have a free path.
- **Reproduction:** The board now lies directly on the guide board. The socket's middle is 1.6 + 3.31/2 = 3.26 mm above the shelf. An 8 mm high funnel reaches 4 mm below that middle, so it extends 0.74 mm below the shelf's top. In the previous version there were 2.54 mm more. No cut-out is mentioned, and the overlap check in section 8 compares the jig with the board's components, not the jig's parts with each other.
- **Impact:** a guide board that extends in front of the socket blocks the funnel, and perhaps the plug's body.
- **Correction:** Require the guide board to end at the socket's edge or have a notch there, still leaving material round the dowels at y 2.2. Extend the overlap check to the jig's own parts and the plug's path.
- **Closure test:** the model moves the plug from back to in without touching the guide board.

## 2. Invariant analysis

Attacks that failed:

- **Contact order.** Header pins enter at 8.54 mm, dowels at 3.5, plastic at 2.54, spring pins at 1.8. Each guide acts first.
- **Bare back.** Both layouts have only the 18 pads and two headers on the back. The shelf arrangement is possible, and the slots leave room beside the dowel holes.
- **Four single-ended inputs.** Three dividers and the sense ground use exactly the ADS1115's four inputs. The converter's ground is the jig's ground, so the subtraction is valid. Every input stays inside ±2.048 V.
- **Dirty measuring pins.** 10 Ω against 15 kΩ is 0.067%, as stated. A 10 Ω sense-ground pin no longer shifts the zero.
- **Step 1.** The capacitors settle through 100 Ω well within the 50 ms wait.
- **Step 2.** With EN low the module draws microamps, so a programmed board passes the 100 mA stage.
- **Feeds.** Exclusive gating, default off and the hardware cut agree across sections 5, 7 and 9.
- **Robot wires.** Both loops are safe when broken. "Safe to enter" needs the clamp open and the plug back, without software.
- **Loading number.** It covers a lost reply, two clients, a restart and a retest. A second start for the same loading returns the first run.
- **500 results.** Confirming them restores `ready`.
- **Expander count.** LEDs, sensors, four JTAG lines and robot signals fit in 32 lines.
- **Simulation.** The stated inputs give nearly the stated results, so the figures can now be reproduced.
- **Traceability.** Release, source stamp, MAC, program hashes and limits are all in the record.

## 3. Risks and next action

**Residual risks, below the finding bar**
- The upper 3V3 limit of 3.45 V is about 5 mV above the 3.445 V that the error budget allows. Write 3.44 V.
- The nest sensor sees "anything" up to 20 mm. The open clamp, a closed lid without a board, and a slow robot gripper must not trip it. The first jig should show this.
- "Clear" needs the cause to be gone, but the drives move only on "clear". Say plainly that a plug left in after an aborted run does not itself block "clear".
- The 1.3 Ω bound on the VBUS pin depends on the spread of the diode's drop. At low radio current it may be nearer 1.7 Ω, which gives about 0.84% in place of 0.76%. That is still inside ±1%.
- How certificates, Wi-Fi details and the first calibration readings reach a new jig is not described.
- The spring pin's current and force remain open, as section 10 says.

**Next action:** correct the text for R2-P2-1 to R2-P2-5, preferably with the three P3 items. A re-check can be limited to those findings: one good, one failed and one golden run walked through the tables in both modes, plus the revised contact check.
