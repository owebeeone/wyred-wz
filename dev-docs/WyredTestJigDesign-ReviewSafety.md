# WyredTestJigDesign — SAFETY-AXIS REVIEW

**Review object:** `dev-docs/WyredTestJigDesign.md`, sha256 `69deed3993450efbdafecaa6e20e4c16efba266e8dd6b0ad0af9d2f1578d226a`, DRAFT, second version, 27 December 2026
**Baseline:** workspace `/Volumes/projects/limbo/wyred-wz`, root HEAD `d677100b8cd9c7c5d5f5c12664069e737719fa2a`. The object is uncommitted, so sources were read from the working tree. The three evidence files matched their given hashes. All four hashes and HEAD were the same at the start and the end.
**Date:** 27 December 2026
**Axis:** Safety: what the text permits to go wrong. Independent, adversarial, read-only. The other axis runs in parallel; nothing here relies on it. Filed verbatim by the lane owner.

**Verdict: NO-GO** — one P1 and ten P2 findings block; six P3 findings do not. I pre-commit to GO on a revision that resolves P1-1 and P2-1 to P2-10 as specified.

---

## 0. Evidence base

**Read in full**
- `dev-docs/WyredTestJigDesign.md`, lines 1-253.
- `dev-docs/WyredEspBoardsResult.md`, lines 1-111.
- `wyred-examples/boards/`: `radio_board.py`, `blocks.py`, `esp32_c5.py`, `esp32_s31.py`.
- `wyred-examples/easyduino_corpus/`: `lib_board.py`, `lib_esp32c5.py`, `lib_esp32s31.py`, `esp32_c5_board.py`, `esp32_s31_board.py`.

**Read in part**
- `dev-docs/WyredRequirements.md`: only the lines for R20, R23 and R31.
- Both saved layouts: position, side and footprint of every part, printed with read-only Python.

**Calculated**
- Stack heights: board under test at 12.14 mm, resting pin tip at 13.9 mm, compression 1.76 mm. These agree with section 4.
- Divider current through the sense-ground pin: (5.0 + 4.7 + 3.3) V / 3 kΩ = 4.33 mA.

**Web**
- [esp-serial-flasher 2.2.0](https://components.espressif.com/components/espressif/esp-serial-flasher): lists the C5 and S31 over UART and USB CDC ACM. It also states that eFuse read and burn are supported.
- [Adafruit 2428](https://www.adafruit.com/products/2428): 16.5 mm free, 13.8 mm compressed. No force, resistance or life is given.
- ADS1115: search-result excerpts of TI's datasheet only. They give 0.15% maximum gain error and 40 ppm/°C maximum drift at ±2.048 V.

**Not done:** the local datasheet PDFs were not searched, the INA226 datasheet was not opened, and the 100,000-board simulation was not rerun. No build or test was run.

## Problem, requirement provenance, and scope

- **Requested outcome:** a larger jig board with matching pogo pins, an AnchorSCAD bracket, hole and USB-C registration, an ESP32 tester, ±1% measurement of the 5 V and 3.3 V rails, status LEDs and perhaps an LCD, automated by Wi-Fi and a robot, for about 1,000 boards. Section 1 (A1-A7) traces this correctly to the operator's words.
- **Problem addressed:** R20 and R23 ask for test points and a production fixture; R31 asks for traceability. The design answers these.
- **Prerequisites:**
  - An external converter is justified by the ±1% requirement.
  - A USB host is a choice, presented as one in section 11. Serial programming is the supported alternative.
  - Checking the existing S3 core against its datasheet is a local prerequisite, not an unauthorized dependency change.
- **Additions beyond the request:**
  - The moving plug is disclosed and put up for confirmation (section 11, choice 3). It is a reasonable answer to "USB C connector alignment", but it brings P1-1.
  - The JTAG connector has no stated use (P3-5).
- **Localized remedies:** every correction below is text in the document, or a small circuit block inside the jig. None needs a change to the boards, AnchorSCAD or Espressif's libraries.
- **Authorized component:** the document only. Everything else is reference. No unauthorized expansion was found.
- **Evidence gaps:** no maker's drawing of the spring pin, and no permitted force on the module's can. Section 10 discloses both, so they are not findings.

## 1. Findings

### [P1-1] Nothing interlocks the moving USB plug with the clamp, the robot or a person's hand
- **Location:** section 7, step table; section 8, "The moving plug"; section 9, step 8.
- **Violated invariant:** a board may be moved only when nothing holds it, and no person may be inside the robot's reach.
- **Sequence:**
  1. Step 8 puts the plug into the socket. No step withdraws it, no sensor reports its position, and no state includes it.
  2. After step 9 the clamp opens. Its only condition is "Power off first".
  3. The robot's only condition to take the board is "Clamp sensor open". It lifts straight up while the plug is still in the socket.
  4. In reverse, a board can be set down onto a plug left forward, because `empty` checks only for a board.
  5. "A lever moves it at first" puts a hand at the jig in step 8, moments before the clamp opens by itself and the robot approaches.
- **Impact:** torn sockets or plugs, repeated unattended on board after board, and a risk of injury. With a hand lever the unattended run (A7) also cannot get past step 8; the document does not say so.
- **Remedy:**
  - Add sensors for "plug fully back" and "plug fully in".
  - Require "plug back" for `empty`, for clamp closing and opening, and for the wired signal that lets the robot in.
  - State that a hand-operated plug and robot operation exclude each other. In robot mode, either the actuator is fitted, or step 8 is skipped and the result says "socket not tested".
- **Closure test:** the state table shows that no transition moves the clamp or admits the robot unless "plug back" is true. A trial with the plug left in ends in `fault`, with the robot signal off.

### [P2-1] The "board fully down" condition cannot become true before the clamp closes
- **Location:** section 4, "Heights"; section 7, rows `loaded`, "Clamp closes" and `empty`.
- **Violated invariant:** every state must be reachable, and `empty` must mean that no board is there.
- **Sequence:**
  1. The resting pin tips are 13.9 mm above the jig board. A seated board is at 12.14 mm.
  2. An unclamped board weighing some grams therefore rests on 18 springs, about 1.8 mm above its seat. The pins' starting force is not given, but section 4 needs about 21 N to seat the board.
  3. `loaded` needs "a board fully down", and the clamp closes only after `loaded`. The two wait for each other.
  4. When the clamp opens, the springs lift the board again. If the same sensor decides `empty`, the jig can report `empty` with a board still in it.
- **Impact:** the automatic cycle deadlocks, or the robot sets a second board onto the first.
- **Remedy:** separate two conditions: "board present, resting on the pins and level", which permits the clamp, and "board seated", checked after clamping and before power. `empty` must use the presence sensor, with a range that covers the raised position.
- **Closure test:** a table of sensor values for no board, resting, tilted, seated and released. Each gives exactly one state.

### [P2-2] The state machine covers only the successful path
- **Location:** section 7, states, step table, and "An emergency stop cuts the actuator's power".
- **Violated invariant:** each abnormal event must lead to a defined, safe and recoverable state.
- **Sequences the text leaves open:**
  - **Emergency stop during a test.** Only the actuator loses power. The text does not say whether the clamp then holds or opens. If it opens, the board moves over live pins, against the rule "Power off first".
  - **Clamp sensor lost during a test.** It is checked at the start only.
  - **Power lost during a test or a flash write.** After a restart the jig holds a clamped, half-programmed board with no result. No start-up state is given.
  - **`fault`.** No row enters or leaves it.
  - **A broken robot wire.** Nothing says that a broken wire must read as "not clear" and "not open".
- **Impact:** live contacts moving on a good board, a clamp closing on a robot, or a jig stuck until someone improvises.
- **Remedy:**
  - Give each state its exits for emergency stop, sensor loss, power loss and timeout.
  - Cut the board's supply in hardware when the clamp sensor opens or the emergency stop acts.
  - State what the clamp does without power.
  - Make both robot signals safe when a wire breaks.
  - After a restart with a board present, go to `fault` and record the run as aborted, never as passed.
- **Closure test:** a table of every state against every event, with no blank cell, and a trial of each on the first jig.

### [P2-3] A start command is not tied to a state, a particular board or an expected type
- **Location:** section 7, "Interface" and the step table; section 9, step 3.
- **Violated invariant:** one verdict belongs to one physical board of the intended type.
- **Sequence:**
  - `POST /runs` "starts a test", but the table starts tests from sensors and never mentions the command. Its effect in `empty`, `testing`, `pass` or `fault` is undefined, and so is a second client's.
  - A repeated key "returns the first run". No lifetime is given. A client that reuses a key, for example after its own restart, receives an earlier board's `pass` for the board now in the jig.
  - The request has no expected type. A C5 mixed into an S31 batch identifies itself, passes as a C5, and goes to the pass tray.
- **Impact:** a stale or wrong-type pass.
- **Remedy:**
  - Say whether the sensor or the command starts a run.
  - Accept a start in one named state only, and refuse others with a clear error.
  - Give each loading a number that the start must quote and the result returns.
  - Define how long keys live, including over a restart.
  - Require the expected board type, and fail on a mismatch.
- **Closure test:** a reused key after a board change, two simultaneous starts, a start in every state, and a C5 in an S31 batch. None gives a pass for the wrong board.

### [P2-4] Results wait for a server confirmation that the interface does not provide
- **Location:** section 7, "Interface" and "Results are kept".
- **Violated invariant:** a stored item needs a defined way to be released.
- **Sequence:** results stay "until the server confirms them", and no new test starts when 500 are waiting. The interface has one POST and two GETs, and none confirms or lists waiting results. Built as written, the jig stops for good after 500 boards, half of the 1,000.
- **Impact:** a certain production stop, probably answered by clearing the store by hand and losing traceability (R31).
- **Remedy:** add a list of unconfirmed results and a confirmation call per run that is safe to repeat. Define what happens when a write to storage fails: no `pass` before the result is stored.
- **Closure test:** 501 runs with confirmation continue. Without it the jig stops with a clear message, and resumes after confirmation without losing a result.

### [P2-5] Loading new programs has no defined access control, integrity check or safe moment
- **Location:** section 5, "by Wi-Fi later"; section 7, "Access"; section 9, steps 4 and 9.
- **Violated invariant:** only an authorized, complete and identified program may reach the tester or a product.
- **Sequence:**
  - The tester's program is loaded over Wi-Fi, and the jig holds the programs written into every board. No call is given for either.
  - The interface is plain HTTP with "a secret key per jig". How the key is used is not stated. If it is sent with each request, anyone able to read traffic on that network can copy it and replace the final program for the whole batch.
  - Nothing forbids an update during a test or with a board clamped. Nothing covers an interrupted update, a return to the previous version, or a new check with the golden board.
- **Impact:** one bad or hostile upload affects up to 1,000 products. A badly timed one leaves the jig dead with a board clamped.
- **Remedy:**
  - Require signed images, or TLS with authentication, for updates.
  - State which calls need the key, and that it never travels in clear text.
  - Allow updates only in `empty`, with two program slots and automatic return to the old one.
  - Check each board program's hash before use, and require the golden board after any update.
- **Closure test:** an unsigned, a truncated and a mid-test upload are each refused, and a power cut during an update leaves a working jig.

### [P2-6] The two protective steps before full power have no circuit that can do them
- **Location:** section 9, steps 1 and 2; section 5, block table; section 6, "5V and 3V3 pins only measure".
- **Violated invariant:** a shorted board must be found before it receives full power.
- **Sequence:**
  - Step 1 measures the resistance of 5V and 3V3 to ground with no power. No block supplies a test current, and section 6 says these pins only measure. The converter would read about 0 V on a good board and a shorted one alike.
  - Step 1 also omits VBUS, the rail that is about to be powered.
  - Step 2 needs a 100 mA limit, then 1 A. The only switch listed has one limit of "about 1 A".
- **Impact:** a short is first met at about 1 A, through one spring pin and the board's tracks. If step 1 is coded anyway, it either passes every board or fails every board.
- **Remedy:** add a small, voltage-limited test current for each of the three rails, switched off before power, and a switch with two limits. Otherwise remove the claims and rely on a stated fast cut-off. Check that a good board starts under the lower limit while it charges its capacitors, and say that EN is held low meanwhile.
- **Closure test:** boards with a deliberate short on VBUS, 5V and 3V3 each stop at step 1. A good board of each type passes steps 1 and 2 repeatedly.

### [P2-7] A worn or dirty measuring pin breaks ±1% without being noticed
- **Location:** section 6, "The other GND pin carries none", and the error table.
- **Violated invariant:** A5: the readings are accurate to ±1%, on every board and not only at the start of a shift.
- **Sequence:**
  1. The three 3 kΩ dividers return to the sense ground. That pin therefore carries 1.67 + 1.57 + 1.10 = 4.3 mA, not none.
  2. A contact of 4 Ω there shifts the zero by 17 mV, which is 0.53% of 3.3 V. Added to the budget's 0.47%, that reaches 1%.
  3. At 10 Ω the shift alone is 1.3%. The rail's own pin adds another 0.33%.
  4. The budget allows 0.06% for "offset, input load, pin and ground". That covers a good pin only.
  5. Dirt can arrive on any board. The golden board is tested once per shift.
- **Impact:** false failures, or false passes near the upper limit, for up to a whole shift. The recorded readings (R31) are wrong as well.
- **Remedy:** correct the statement about the ground pin. Use a much lighter divider or buffered inputs, or return the divider current elsewhere. Add a contact check on every board, such as comparing the two GND pins before power, with a stated limit. Count cycles, and set limits for cleaning and replacing pins.
- **Closure test:** with 10 Ω in series with the sense ground and then with each rail pin, the reading stays within ±1% or the jig reports a contact fault.

### [P2-8] VBUS is never measured to ±1% under load
- **Location:** section 6, "VBUS is measured at its pad when the moving plug supplies the board"; section 9, steps 2, 6 and 8.
- **Violated invariant:** A5 for the 5 V rail, and step 6's own claim, "Supply under load".
- **Sequence:** the board runs from the VBUS pad through step 7. By section 6, VBUS is then valid only "before the load is switched on". At 0.5 A the pin loses up to 50 mV, or 1.0% by the document's figures, on top of 0.45%. The plug, which would free the pad for measuring, arrives in step 8, where no measurement is listed. The board also has no load switch: its regulator starts with VBUS (`lib_board.py`, `_buck`, EN joined to VIN), so "before the load" needs a definition.
- **Impact:** the 5 V reading at the moment that matters is outside the requirement, but is stored like a good one.
- **Remedy:** measure all rails under full load while the plug supplies the board, or correct for the known current with a measured contact resistance. Mark each stored reading with its supply path and load. Define the no-load reading as "EN held low".
- **Closure test:** compare with a calibrated meter on the board at 0.5 A. Every VBUS value reported as ±1% agrees within ±1%.

### [P2-9] Step 5 claims to test the light, but the jig cannot see it
- **Location:** section 9, step 5 ("blink the light", finds "light"); section 5, block table.
- **Violated invariant:** a step must be able to fail for the defect it says it finds.
- **Sequence:** the LED pad joins the processor's pin, before the 1 kΩ resistor and the diode (`lib_board.py`, `_led` and `JigPads`, whose text says "so that the jig can see the light's signal"). With the LED missing, reversed or unsoldered, that signal is unchanged. No light sensor is listed. The power light is not mentioned either.
- **Impact:** boards with a dead light pass.
- **Remedy:** add a light sensor for each LED at its place on each board (the places differ between C5 and S31). Otherwise claim only "LED signal" and list both lights under "Not covered".
- **Closure test:** a board with the status LED removed fails step 5, or the document says that it passes.

### [P2-10] An upside-down board fits the dowels, although the text says that it fits one way only
- **Location:** section 3, "It fits one way only"; section 7, `loaded`.
- **Violated invariant:** a wrongly placed board must be kept out before the clamp applies force.
- **Sequence:**
  1. The holes are at x 5.2 and 20.2 on a board 25.4 wide, symmetric about the middle (12.7).
  2. A board turned over about its long axis puts both holes over the dowels, and keeps the same outline between the side walls. Only rotation in the plane was considered.
  3. The spring pins then point at the component side. The VBUS pin (17.5, 14.0) meets board position (7.9, 14.0). On the S31 the BOOT button is centred at (7.6, 13.9). The 5V pin meets the RESET button at (17.8, 14.0) in the same way.
  4. The clamp comes down on the header pins, which now point up.
- **Impact:** crushed buttons and small parts, bent headers, damaged spring pins. It is most likely when a person loads boards, which section 8 allows.
- **Remedy:** correct the claim. Add a feature or sensor that rejects an inverted board before the clamp moves, such as a check that the USB shell is above the board or that both header plastics are in their slots.
- **Closure test:** a board of each type offered in all four orientations. Only the right one permits the clamp.

### [P3-1] The calibration and golden-board checks are not conditions for starting a test
- **Location:** section 6, "Proof".
- **Violated invariant:** a check that protects results must not be possible to skip.
- **Sequence:** the jig refuses to test when the golden board's readings have moved. It does not refuse when the check was never done, when the stored calibration is missing, or when it cannot tell that a shift has begun. No clock source is given, though every result carries the time. In a robot cell nobody is assigned to load the golden board.
- **Impact:** a skipped check looks like a good one.
- **Remedy:** require valid calibration and a golden check younger than a stated time or number of boards, for each type, after every restart. Name the source of the time.
- **Closure test:** with calibration erased or the check expired, a start is refused with its reason.

### [P3-2] The header pins reach the guide board before the dowels engage
- **Location:** section 3, "a board is lined up before it touches one"; section 4.
- **Violated invariant:** guidance must act before the first part that can be damaged.
- **Sequence:** header pins end 8.54 mm below the board, and the guide board's top is 2.54 mm below a seated board. The pin ends therefore reach the slots 6.0 mm above the seat. The dowels are only said to be taller than the spring pins, which rest 1.8 mm above the seat. Neither the walls' height nor the slots' clearance is given. A board 2 mm off can land with its pins on the guide board.
- **Impact:** bent header pins on good boards.
- **Remedy:** make the walls guide the board from more than 6 mm above the seat, or make the dowels that long. Give the slot clearance and the required order of contact.
- **Closure test:** the AnchorSCAD check lowers a board that is 2 mm off, and the wall touches first.

### [P3-3] The list of what is not covered is incomplete
- **Location:** section 9, "Not covered".
- **Violated invariant:** a pass must not claim more than was tested.
- **Sequence:** the list names buttons, the second plug direction and "header pins without a pad". The four JTAG signals have pads and spring pins, but no step tests them.
- **Impact:** an open or shorted JTAG line passes unnoticed, and a reader assumes it was tested.
- **Remedy:** test these lines as ordinary pins in step 5, or list them as not covered.
- **Closure test:** each of the 18 pads is matched to a step or to the list.

### [P3-4] The final program is never seen to run
- **Location:** section 9, step 9.
- **Violated invariant:** `pass` should describe the board as it is shipped.
- **Sequence:** the program is written and read back, then the result is stored. If the stored image is the wrong one for the type or does not start, reading it back still succeeds.
- **Impact:** a wrong file in the jig can pass a whole batch of boards that do not start.
- **Remedy:** restart the board, and check its start-up message, version and type before storing `pass`.
- **Closure test:** a final program that is intact but does not start gives `fail`.

### [P3-5] The JTAG connector has no use, and no rule protects the boards' eFuses
- **Location:** section 5, "Connectors: JTAG"; section 9.
- **Violated invariant:** irreversible actions on a product must be excluded or explicitly authorized.
- **Sequence:** no test uses JTAG. The result document says that the JTAG pads "normally need" a setting burnt into the chip. The chosen flasher library supports burning eFuses. The design is silent, so a later program could burn that setting to make the connector useful.
- **Impact:** a permanent change to products, and an extra connector that was not requested.
- **Remedy:** state that the jig never burns an eFuse, and leave that function out of its program. Remove the JTAG connector, or give its purpose and say when a probe may be attached.
- **Closure test:** the tester's build contains no eFuse write call, and a comparison before and after a test shows no changed eFuse.

### [P3-6] Nothing is said about static electricity
- **Location:** sections 5, 7 and 8. The document does not contain the subject.
- **Violated invariant:** handling must not damage good boards or the tester.
- **Sequence:** boards are carried by a suction cup, slide along printed plastic walls, and meet all 18 pins at almost the same moment. The board's surge diodes are only at VBUS, D+ and D-. EN, BOOT, serial and JTAG go to the module without one. The jig lists 330 Ω in signal lines, but no surge protection.
- **Impact:** hidden damage in about 1,000 boards, or a tester that fails from time to time.
- **Remedy:** require grounded or dissipative contact surfaces, a grounded gripper and jig, and protection at the jig's exposed lines. Consider GND pins that touch first.
- **Closure test:** the parts list and bracket notes name each measure, and the resistance from contact surfaces to ground is measured on the first jig.

## 2. Invariant analysis

Attacks that failed:

- **Two sources on one rail.** One switch feeds VBUS "by pad or by plug", so both paths have the same source. The board's own diode blocks current from 5V back to VBUS. The jig never drives 5V or 3V3.
- **Two USB hosts on D+ and D-.** The USB switch starts disconnected and selects one path. This respects the result document's warning about using the socket and the pads together.
- **Feeding an unpowered board through its signals.** The rule is explicit (section 5). EN and BOOT are only pulled low, and the other lines have 330 Ω.
- **Hot contact in normal order.** Power is off by default, comes on after clamping, and goes off before opening. The normal path holds; the abnormal ones are P2-2.
- **Mirrored pin pattern.** With the board face up, the pattern is correctly not mirrored, and a comparison by place and signal is required.
- **Converter arithmetic.** Gain, drift and divider figures reproduce as 0.19% and 0.17%. Dividing by 3 keeps 5 V inside the ±2.048 V range. The total is sound for a good contact.
- **Stack heights and force.** 12.14 mm, 13.9 mm, 1.76 mm and about 21 N all reproduce.
- **A board rotated by 180°.** No holes lie over the dowels, as claimed. Only turning it over defeats this (P2-10).
- **Programming route.** The flasher's page lists both chips over USB and serial. No new dependency work is needed.
- **Safety over Wi-Fi.** Robot clearance and clamp position are wired, and the emergency stop does not depend on software. The principle is right; its details are missing.
- **Lost reply to a start.** The repeated key prevents a second test in the simple case.
- **Serial number mix-up.** The number is read from the chip in the same run, not typed.

## 3. Risks and next action

Residual risks below the finding bar:

- The clamp's force on the module's can is unverified. Section 10 says so.
- The push of the USB plug, and the pull when it withdraws, act sideways on two dowels in circuit-board holes. Hole wear should be inspected along with the pins.
- "Power off" should mean that the rails were measured as discharged, not only that the switch was opened.
- If the GND supply pin fails while powered, return current may look for other paths. The contact check asked for in P2-7 should cover both GND pins.
- Limits for a good board should be narrowed by the measurement error, so that a board just outside ±5% is not accepted.
- The radio limits come from good boards. Those boards must be chosen and recorded.

**Next action:** revise the document. Start with one complete table of states, events and interlocks (P1-1, P2-1, P2-2, P2-3), then the measuring circuit and test order (P2-6, P2-7, P2-8), then the remaining items. Return it for a check of the listed findings only.
