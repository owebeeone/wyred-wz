# WyredTestJigDesign — CONSISTENCY-AXIS REVIEW

**Review object:** `dev-docs/WyredTestJigDesign.md`, sha256 `69deed3993450efbdafecaa6e20e4c16efba266e8dd6b0ad0af9d2f1578d226a`, DRAFT, design only, second version, 27 December 2026
**Baseline:** root HEAD `d677100b8cd9c7c5d5f5c12664069e737719fa2a`. Files were read from the working tree, since the object is uncommitted. All four tuple hashes and HEAD matched at the start and again at the end.
**Date:** 27 December 2026
**Axis:** Consistency: the document against itself, its controlling documents and the board sources, plus the SURFACE section. Independent, adversarial, read-only. The other axis runs in parallel; nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — seven P2 findings block; five P3 findings do not. I pre-commit to GO on a revision that resolves P2-1, P2-2, P2-3, P2-4, P2-5, P2-6 and P2-7 as specified.

---

## 0. Evidence base

**Read in full**
- The object, lines 1 to 253.
- `wyred-examples/boards/radio_board.py`, `esp32_c5.py`, `esp32_s31.py`.
- `wyred-examples/easyduino_corpus/lib_board.py`, `lib_esp32c5.py`, `lib_esp32s31.py`, `esp32_c5_board.py`, `esp32_s31_board.py`.
- `wyred-3d/src/wyred_3d/board.py`.
- `dev-docs/WyredEspBoardsResult.md`.

**Read in part**
- `dev-docs/WyredRequirements.md`: R20, R23, R31 and the "What each later item needs from us now" table.
- `lib_esp32s3.py` lines 1 to 60; `lib_esp32.py` lines 60 onward.
- `wyred-parts/src/wyred_parts/shapes.py`, `RadioModule` (lines 457 to 495).
- `wyred-kicad/wyred_kicad/scene.py` lines 622 to 662; the registration-hole record; hole checks in `run_radio_board_tests.py`.

**Data extracted**
- Positions, sides, nets and designators of the pads, headers, socket, module and holes, from both saved layouts.
- Part areas from the generated scenes in `wyred-3d/build/from-source/3d/`. Those scenes date from 09:32, before the 10:11 layouts, and contain no holes. I used them only for part outlines.

**Outside sources**
- TI ADS1115 datasheet (electrical table, input multiplexer).
- ESP32-C5-WROOM-1 datasheet, current table (pp. 33-34).
- esp-serial-flasher 2.2.0 component page and its USB example page.
- Adafruit product 2428.

**Not verified**
- The RobotShop page (120 g force) returned HTTP 429 twice.
- The INA226 datasheet, the TI link's own table (the linked page showed only contents and revision history; I used TI's PDF instead), the S31 datasheet and the LCD were not opened.
- The simulation's figures were not reproduced. The document gives no script for it.

**Calculations.** My results beside the document's:

| Item | Document | Mine |
|---|---|---|
| Board above the jig board | 12.1 mm | 8 + 1.6 + 2.54 = 12.14 mm |
| Spring pin tip at rest | 13.9 mm | 16.5 - 1.0 - 1.6 = 13.9 mm |
| Compression | 1.8 of 2.7 mm | 1.76 of 2.7 mm |
| Free space under header pins | 3.6 mm | 12.14 - 8.54 = 3.60 mm |
| Force | 21 N | 18 x 0.12 kg x 9.81 = 21.2 N |
| Bending | 0.12 mm | 0.127 mm (simple beam, 38 mm, central load, E = 22 GPa) |
| Farthest pad | 27 mm | 27.4 mm from the point midway between the holes |
| Worst-case shift | 0.56 mm | 0.29 mm from play in the board under test alone (0.075 mm radial); 0.57 mm if the dowels have equal play in the jig |
| ADS1115 gain and drift | 0.19% | 0.15% + 40 ppm/°C x 10 °C = 0.19% |
| Divider | 0.17% | 0.133% + 0.033% = 0.17% |
| Sum, 3.3 V / 5 V | 0.47% / 0.45% | 0.47% / 0.46% from the rounded rows |

## Problem, requirement provenance, and scope

- **Requested outcome.** The operator asked for a larger jig board with pogo pins matching the boards; an AnchorSCAD bracket; registration by holes and USB-C; an ESP32 tester; 5 V and 3.3 V measured to ±1%; LEDs and perhaps a small LCD; and automation by Wi-Fi and a robot. Section 1 records these faithfully as A1 to A7.
- **Observed problem.** Two boards share 18 pads and two holes, and about 1,000 are to be tested. The board sources support this.
- **Prerequisites.** Checking the S3 core against its datasheet is necessary: `lib_esp32s3.py` says "NOT CHECKED AGAINST A DATASHEET". The two added holes were authorised by the operator. Choosing an exact spring pin before layout is justified by section 10.
- **Alternatives.** The document uses an existing library route for USB programming, and the component page supports it. No tool or library change is demanded. All findings below have local text remedies.
- **Scope.** Line 25 limits new work to the jig, bracket, part records and firmware. AnchorSCAD and Espressif's libraries are reference only. I found no unauthorised expansion. The clamp actuator and moving plug go beyond the literal words, but they serve A7 and A3, and section 11 offers them for confirmation.

| # | Met? | Gap |
|---|---|---|
| A1 | Yes | |
| A2 | Yes in intent | P3-1 |
| A3 | Yes | P3-2 qualifies the "one way only" claim |
| A4 | Yes | |
| A5 | Not in every step that measures | P2-3 |
| A6 | Yes | |
| A7 | Not as sequenced | P2-1, P2-5, P2-6 |

- **Conclusion.** The scope is sound. The blockers are internal contradictions and missing blocks, not scope.

## 1. Findings

### [P2-1] The `loaded` state cannot be reached, because the springs hold an unclamped board up
- **Location:** section 7, line 175 ("Sensor sees a board fully down"), against section 4, lines 88 to 90.
- **Violated invariant:** each state's entry condition must be reachable from the state before it.
- **Sequence:** The robot sets a board down and withdraws. The clamp is open. The resting pin tips stand 13.9 mm above the jig board, but a fully seated board is at 12.14 mm. Full compression needs about 21 N, and a small board's own weight is a tiny fraction of that. The board therefore rests about 1.8 mm high. `loaded` never comes, so the clamp is never allowed to close.
- **Impact:** The automatic cycle deadlocks on the first board. If the sensor is loosened informally, it no longer proves seating.
- **Correction:** Define `loaded` as "present and on the dowels, resting on the springs". Move the "fully down" check to `clamped`. State the sensor's threshold for each. State that the board also rises about 1.8 mm when the clamp opens.
- **Closure test:** A table of board height, sensor reading and clamp position for every state, using the section 4 heights, with every transition reachable.

### [P2-2] Test step 1 has no hardware that can do it
- **Location:** section 9, step 1 (line 218), against section 5's block table and line 147.
- **Violated invariant:** every test step must be possible with the listed blocks.
- **Reproduction:** Step 1 measures the resistance of 5V and 3V3 to ground with no power. That needs a known test current into each rail. Section 5 lists none, and line 147 says the "5V and 3V3 pins only measure". The ADS1115 measures voltage only. The 2 kΩ + 1 kΩ dividers also put 3 kΩ across each rail, which limits what can be seen. VBUS is not checked at all.
- **Impact:** The short-circuit check that protects the board and jig before power-on cannot be built as designed.
- **Correction:** Add a small switched, current-limited source for the rails, with its voltage kept low enough not to turn on the chips. State the pass limit with the 3 kΩ divider included. Otherwise, replace step 1 with a current-limited power-on. Amend line 147 and the rule on line 131 to match.
- **Closure test:** Each quantity in step 1 maps to a named source, a named converter input and a numeric limit.

### [P2-3] VBUS is outside ±1% when it is measured under load through the pad
- **Location:** section 6, lines 142 to 149, against section 9, steps 2 and 6.
- **Violated invariant:** A5, and the document's own rule: "a pin that carries the supply cannot measure it".
- **Reproduction:**
  - The pad supplies the board until step 8. Step 6 then says "Radio on full: measure the rails again", which includes VBUS as section 6 defines the rails.
  - At the document's 0.5 A, the pin loses 0.5 to 1.0%. Added to the 0.45% budget, that is up to 1.45%.
  - With the C5's datasheet peak of 403 mA at 3.3 V, I estimate about 0.31 A at the input. That gives up to about 1.1% in total.
  - The stated escape, measuring "before the load is switched on", names no load switch. The board has none, because VBUS feeds the diode and regulator directly.
- **Impact:** A 5 V reading that the operator asked for is reported outside its accuracy, with nothing to mark it. Results may be judged on it.
- **Correction:** State which rails are valid in which step. For example, in step 2 measure VBUS with EN held low. In step 6 measure only 5V and 3V3. In step 8 measure VBUS at its pad under full radio load, with the plug supplying. Mark any other VBUS reading as indicative.
- **Closure test:** A step-by-rail table giving supply path, load and worst-case error, with every reported rail at or below 1%.

### [P2-4] The power block cannot do what sections 6 and 9 need
- **Location:** section 5, line 118, against section 6, line 148, and section 9, steps 2 and 8.
- **Violated invariant:** the block list must provide the functions the test uses.
- **Reproduction:**
  - The table lists one switch with "about 1 A limit". Step 2 needs a 100 mA limit first, then 1 A.
  - The switch feeds "by pad or by plug", but no selector is listed. If both paths are joined, the VBUS pad pin still carries current while the plug supplies. Line 148's accurate VBUS reading is then invalid.
  - The 100 mA stage does not say what EN does. A golden board, or a retested one, already holds the final program. If that program starts its radio, the board can draw over 100 mA and fail step 2.
- **Impact:** Step 2's protection is missing, step 8's VBUS reading is wrong, and good programmed boards may fail.
- **Correction:** List two independently switched VBUS outputs, pad and plug, never both on. List how the two limits are made. State that EN is held low during the 100 mA stage.
- **Closure test:** A truth table of pad feed, plug feed, limit and EN for steps 1 to 9. A programmed golden board passes step 2.

### [P2-5] The moving plug is missing from the robot sequence
- **Location:** section 8, lines 208 and 209; section 9, step 8; section 11, choice 3; against section 7's states and steps.
- **Violated invariant:** A7, and matching insert and withdraw actions.
- **Reproduction:** Step 8 is in every test, but the plug is moved "by a lever at first" and "by hand first". Section 7 has no step in which a person or an actuator moves it. No plug-position sensor or plug actuator is named. Nothing requires the plug to be withdrawn before "Takes the board to the pass or fail tray", whose only condition is "Clamp sensor open".
- **Impact:** An unattended run stops at step 8. If the plug is left in, the robot pulls upward on a board held by its USB socket, which can damage the board or the jig.
- **Correction:** Add plug-in and plug-out to the sequence, with their actor, a sensor and a time limit. Make "plug withdrawn" a wired condition for removing the board. State what an automated run does before the plug actuator exists: either step 8 is skipped and recorded as "not tested", or automation waits for the actuator.
- **Closure test:** Walk through one robot cycle with no person present, and one failure at step 8. Both end with the plug out and the board removable.

### [P2-6] Two different things start a test
- **Location:** section 7, line 177, against line 184.
- **Violated invariant:** one unambiguous start command. This is a SURFACE finding.
- **Reproduction:** The step table says the jig runs the test when the "Clamp sensor closed" condition is met. The interface says "`POST /runs` starts a test". Read cold, a robot programmer cannot tell which is true. If the clamp starts it, a later `POST` may start a second run or fail. If `POST` starts it, the table omits a needed step. The document also does not say in which states `POST` is accepted, or what it returns otherwise. The "same key" on line 185 is undefined, and line 191 uses "secret key" for something else.
- **Impact:** Clients will be written to one reading. Changing it later breaks them.
- **Correction:** Choose one trigger and put it in the table. Give the accepted states and the refusal reply. Name the repeat-protection value separately, for example `request_id`, and say who creates it.
- **Closure test:** A state-by-command table with one defined result in every cell, including a repeated `POST` and a `POST` in `empty`, `testing` and `fault`.

### [P2-7] The result record omits the board's own release, which the controlling requirements ask for
- **Location:** section 7, lines 189 and 190, and section 9, step 9 ("Traceability (R31)"), against `WyredRequirements.md`.
- **Violated invariant:** R31: "Every board can be traced to its exact source, parts, tools and firmware, with a revision and space for a serial number". The same document's production-test row asks for "Release number and serial in test results".
- **Reproduction:** The record holds board type, MAC, readings, three versions, jig number and time. It has no board release or source stamp. Two revisions of the C5 board give records that differ in nothing that identifies the revision.
- **Impact:** A fault limited to one board revision cannot be traced from the test results, though the document claims to cover R31.
- **Correction:** Add the board's release number or source stamp, and say where it comes from, for example set per batch with the run request. If parts traceability is left to another record, say so.
- **Closure test:** Two records from different board revisions can be told apart, and each leads to one source release.

### [P3-1] The clamp-pad anchor does not give the shared place on the can
- **Location:** section 8, line 204 (`part` U2, `top`), against section 4, lines 93 and 94.
- **Violated invariant:** the bracket's anchors must give the positions the design states.
- **Reproduction:** In `board.py`, `part(name, "top")` returns the centre of the whole part, antenna included. That is y 40.75 on the C5 and y 49.25 on the S31. The shared area is y 37.6 to 47.2, with its middle at 42.4. The S31's anchor is 2 mm outside it, and off the C5's can.
- **Impact:** A bracket built from the S31 anchor misses the C5's can. One built from each board's own anchor differs by 8.5 mm between boards.
- **Correction:** Derive the pad from the overlap of the two cans, and use `top` only for height.
- **Closure test:** The computed clamp area lies on both cans.

### [P3-2] "It fits one way only" is not true of a board laid face down
- **Location:** section 3, line 57.
- **Violated invariant:** the stated foolproofing.
- **Reproduction:** The holes are at x 5.2 and 20.2 on a 25.4 mm board, so they mirror onto each other. A board turned over about its long axis still has both holes over the dowels. The text considers only a board turned round.
- **Impact:** The dowels do not reject a face-down board. The pins could then press on its component side.
- **Correction:** Limit the claim to rotation, and name what rejects a face-down board, such as the funnel, the walls or a presence sensor that sees the can.
- **Closure test:** The overlap check of section 8 includes a face-down board and shows it cannot be accepted as `loaded`.

### [P3-3] The interface lacks the other half of several actions
- **Location:** section 7, lines 169 to 191; section 6, lines 163 to 165. This is a SURFACE finding.
- **Violated invariant:** lifecycle pairs and a complete first-day path.
- **Reproduction:** Reading the interface cold, I could not find:
  - how a server confirms a result, though results are kept "until the server confirms them";
  - how to leave `fault`, or how to stop a run;
  - how to load the board programs and the limits;
  - how to run the golden-board test or store the calibration;
  - which state shows "refuses to test" or "500 results waiting";
  - that Wi-Fi requests get no reply in step 7, when the jig's radio is silent.
- **Impact:** The operator or robot programmer must guess. A blocked jig may look idle.
- **Correction:** Add these commands or name their non-HTTP route. Add a reason field to the state. State the silent period and its longest duration.
- **Closure test:** First-day walkthrough from the text alone: load programs, calibrate, run, confirm, clear a fault.

### [P3-4] The coverage claims are wider than the test
- **Location:** section 9, step 5 ("Pins, light") and line 232.
- **Violated invariant:** the "Not covered" list must be complete.
- **Reproduction:** Step 5 can see the light's signal on its pad. No light sensor is listed, so a missing or reversed LED passes. `lib_board.py` says the pad shows "the light's signal". The four JTAG pads go to a connector and no step tests them, but the list excludes only "header pins without a pad". The power LED is also untested.
- **Impact:** A `pass` is read as proving more than it does.
- **Correction:** Add these items to "Not covered", or add a light sensor and a JTAG pin test.
- **Closure test:** Each pad and LED maps to a step or to the "Not covered" list.

### [P3-5] The manual mode contradicts the clamp's closing condition
- **Location:** section 8, line 210 ("the same bracket works without a robot"), against section 7, line 176.
- **Violated invariant:** both promised modes must work with the stated states.
- **Reproduction:** The clamp closes only by the jig's actuator, after the robot's wired "clear" signal. With a hinged lid there is neither. The document does not say what replaces them or how the mode is chosen.
- **Impact:** Bench use, which section 11 recommends starting with for the plug, has no defined sequence.
- **Correction:** Add a manual row: the lid sensor replaces the actuator and the "clear" signal, with a named mode setting and its default.
- **Closure test:** A manual cycle from `empty` to `empty` using only the documented conditions.

## 2. Invariant analysis

Attacks that failed:

- **Pads.** All 18 are on the back, at the same places on both boards, x 7.9 to 17.5 and y 14.0 to 29.2. Nets agree with the pad table in `WyredEspBoardsResult.md`.
- **Mirroring.** The board lies face up over the jig, so an unmirrored pattern is right.
- **Holes.** Both layouts have them at (5.2, 2.2) and (20.2, 2.2). The part record says 2.1 mm with no copper within 0.5 mm. The board test checks place, size and 0.45 mm of clearance.
- **`hole` anchor.** The older generated scenes have no holes, but the exporter accepts unplated holes of 2.0 mm and more. A new export should therefore provide H1 and H2.
- **Other anchors.** `edge` of J1, `pad` of TP1 to TP18, and `part` J3 and J4 all exist, with those designators, on both boards.
- **Outlines and heights.** Outlines, antenna overhang, USB shell (8.94 x 3.31 mm, 0.3 mm past the edge), header dimensions and the C5's can agree with the sources and shape records.
- **Stack, force and bending** agree with my results in section 0.
- **±1% budget.** The converter's gain, drift and offset are correct. AIN0, AIN1 and AIN2 can each be measured against AIN3, so three rails against one ground pin is possible. Dividing by 3 keeps 5 V at 1.67 V, inside ±2.048 V. The budget holds for the sense-only 5V and 3V3 pins.
- **Current range.** ±81.92 mV across 50 mΩ gives 1.64 A, which matches "up to 1.6 A". The 81.92 mV figure is from memory.
- **USB programming.** Version 2.2.0 lists the C5 and S31 for both serial and USB. The example names an S3 as host. Its shown target is an S3, not a C5 or S31, and it tells users to power the target separately, which this jig does.
- **Controller pins.** I count about 23 signals before LEDs, sensors and robot wires. The module with 8 MB PSRAM has about 33 usable pins. The port expander is a reasonable choice, and I found no unavoidable pin conflict.
- **Spring pin length.** 16.5 mm free and 13.8 mm compressed agree with the seller's page, as does the 2.7 mm of travel.
- **Section 10** states openly that the spring pin, can force, plug size and S31 datasheet are unsettled.

## 3. Risks and next action

**Residual risks, below the finding bar**
- The worst-case shift of 0.56 mm leaves 0.19 mm to the pad's edge. The document does not say whether it includes the dowels' play in the jig's own boards, or how they are held there. My estimate suggests that it does.
- The simulation cannot be repeated from the document. Its script or inputs should be kept with the design.
- The 120 g force is for a similar pin and could not be checked. Force and bending scale directly with it.
- Sockets for the spring pins, recommended in section 11, will change every height in section 4. The document says so.

**Next action:** revise the document's text for P2-1 to P2-7, then re-review those seven only. The most useful single addition is one table of states and test steps giving supply path, clamp, plug, EN, valid rails and allowed commands. It would close most of them together.
