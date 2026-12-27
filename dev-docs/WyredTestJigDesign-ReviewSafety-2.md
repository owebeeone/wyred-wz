# WyredTestJigDesign — SAFETY-AXIS REVIEW, ROUND 2

**Review object:** `dev-docs/WyredTestJigDesign.md`, sha256 `fea7d63265ccefc1e3344354db6ae997c891204881e2fac20065e690058e0618`, DRAFT, third version, 27 December 2026. With it, `dev-docs/WyredTestJigDesign-RemPlan.md`, sha256 `7cd36c5ce4e029a25133e2dcb6a2b764bbaf67fb73750bf14515e648c4b5634a`
**Baseline:** workspace `/Volumes/projects/limbo/wyred-wz`, root HEAD `d677100b8cd9c7c5d5f5c12664069e737719fa2a`. Both documents are uncommitted and were read from the working tree. HEAD and both hashes were the same at the start and the end.
**Date:** 27 December 2026
**Axis:** Safety: what the text permits to go wrong. Independent, adversarial, read-only. The other axis's round-2 report was not seen or sought. Filed verbatim by the lane owner.

**Verdict: NO-GO** — five P2 findings block: one part of a round-1 finding that is still open (P2-10), and four in the changed text (P2-11 to P2-14). One P3 does not block. None is architectural; each has a local text or small-circuit remedy. I pre-commit to GO on a revision that resolves P2-10, P2-11, P2-12, P2-13 and P2-14 as specified.

---

## Prior-finding closure table

| ID | Disposition claimed | Verified on the new text | Status |
|---|---|---|---|
| P1-1 plug interlock | Two switches, "plug back" wired, lever and robot exclude each other | "Safe to enter" is "clamp open" and "plug back" in series, without software. `empty`, `pass` and `fail` need the plug back. In robot mode without a plug drive, step 8 is skipped and reported | **Closed** |
| P2-1 clamp deadlock | "Resting" and "seated" separated | At 1.8 mm up the header pin ends are 4.9 mm above the jig board, so they break the 6 mm beams. `loaded` is reachable, and a released board never reads as `empty` | **Closed** |
| P2-2 abnormal events | State and event table, hardware interlock | Emergency stop, sensor loss, power loss, timeout and broken wires have results. Feeds go off in hardware, and drives hold without power | **Closed** |
| P2-3 start, stale result, type | Loading number, expected type | A repeated start, two clients and an old number cannot give a second test or an old pass. A wrong type fails | **Closed** |
| P2-4 confirmation | List and confirm calls | Both exist, and confirming is safe to repeat. A result that cannot be stored gives `fault` | **Closed** |
| P2-5 program loading | Certificates, signatures, two versions, only in `empty` | All present, with hash checks and return to the old version | **Closed** |
| P2-6 short test | Test source, two limits | A 20 Ω short reads 33 mV, as stated. VBUS is included. EN is low at 100 mA | **Closed** |
| P2-7 dirty measuring pin | Lighter dividers, sense ground measured, contact checks | The ±1% part is fixed: 10 Ω in series with 15 kΩ gives 0.07%, and the sense ground carries almost nothing. The new check of the 5V contact does not work as written: see P2-13 | **Closed; new finding P2-13** |
| P2-8 VBUS under load | Validity table | Valid in steps 2 and 8 only, and every reading is marked | **Closed** |
| P2-9 light | Claims the signal only | Step 5 and "Not covered" agree | **Closed** |
| P2-10 wrongly placed board | Claim corrected, beams and nest sensor | Upside down is rejected before the clamp moves. A board **turned round** is not | **Open in part** |
| P3-1 golden board enforced | Refuses without it | It is now a condition, but it blocks its own remedy: see P2-11 and P2-12 | **Closed; new findings** |
| P3-2 order of contact | Height table | Walls act at 12 to 9 mm, header pins arrive at 8.5 mm. Slot clearances of 1.43 and 0.48 mm reproduce | **Closed** |
| P3-3 JTAG pads | Tested in step 5 | Present | **Closed** |
| P3-4 final program | Restarted, reports version and type | Step 9 | **Closed** |
| P3-5 JTAG connector, eFuses | Removed; never burns | Section 5 | **Closed** |
| P3-6 static electricity | Earthing, surfaces, diodes | Section 5 | **Closed** |

## Changed-range analysis

| Changed part | Attack | Result |
|---|---|---|
| 3, 4 mechanical stack | Recalculated heights, slots and the four orientations | Seat 11.6 mm, resting tip 13.4 mm, compression 1.8 mm. All reproduce. A turned board defeats the beams (P2-10) |
| 5 feeds and interlock | Both feeds on; reverse current; clamp opening under power | Gates exclude both feeds, and the interlock needs no software. The candidate switch's blocking while switched off was not confirmed (section 3) |
| 6 measuring circuit | Dirty pins, ground shift, converter load, sums | The error budget holds. The 5V contact check (P2-13) and the golden comparison (P2-12) do not |
| 7 sensors, wires, states | Each state against each event, power loss, robot order | No path was found that powers an unclamped board or lets the robot in with the plug engaged. Clearing a `fault` from a distance is P3-7 |
| 7 interface | First start after a restart, manual use, repeated and competing starts | Repeats are safe. A golden run is refused (P2-11), and manual mode has no way to receive its settings (P2-14) |
| 9 test order | Feed column, charging time, programmed boards | Consistent. 50 ms is enough for about 44 µF through 100 Ω |

## 0. Evidence base

**Read in full:** the new design and the remediation plan. **Also read:** the round-1 consistency report. My round-1 readings of the board sources and layouts were reused; the tuple does not list those files, and I did not hash them again. The size of the supplied diff was checked, but its text was not opened, because I read the whole new document instead.

**Calculated (read-only Python)**
- Heights of the header pin ends for a seated, a resting and a turned board.
- The turned header rows. They cover exactly the same range as the correct ones: C5 y 4.95 to 43.05, S31 y 3.87 to 52.13.
- The fall of the feed diode against that of a 10 Ω pin when 1.42 mA is added.

**Datasheet text search**
- ESP32-C5-WROOM-1: with the enable pin low the chip draws 0.002 mA.
- B5819W: forward voltage is stated at 1 A and 3 A only. Its curve was not readable as text.

**Web:** search excerpts for the TPS2553. They confirm 75 mA to 1.7 A and reverse-voltage protection, but not blocking while switched off.

**Not done:** the simulation was not rerun. No build or test was run.

## Problem, requirement provenance, and scope

- **Requested outcome:** unchanged. A1 to A7 still record the operator's words correctly.
- **Additions since round 1:**
  - Two feeds, hardware interlock, test source, contact checks and sensors each answer a round-1 finding or A5.
  - Certificates, signatures and two program versions answer P2-5.
  - The manual mode serves the hand-first choice in section 11.
  - The changed stack is explained in the remediation plan: room for seat switches and slot clearance.
- **Necessity:** none of these needs a change to the boards, AnchorSCAD or Espressif's libraries. The new part records are inside the declared scope.
- **Alternatives:** the remedies below use parts already listed, or text. The only possible addition is a small reference or two more beams.
- **Conclusion:** no unauthorized expansion. The jig has grown, but by what its automatic operation needs.
- **Evidence gaps:** the spring pin's force, current and drawing, and the permitted force on the can. Section 10 discloses them.

## 1. Findings

### [P2-10, open in part] A board turned round breaks both header beams, so the clamp closes on it
- **Location:** section 3, "Turned round"; section 7, header beams and the "Upside down, turned, tilted" row, and the sentence after that table.
- **Violated invariant:** a wrongly placed board must be kept out before the clamp applies force. This was the round-1 closure test: only the right orientation permits the clamp.
- **Sequence:**
  1. Turned by 180°, the header rows occupy the same range of y on both boards, so the pins enter the same slots.
  2. The board rests on the dowels (3.5 mm up) near y 2.2, and on the spring pins (1.8 mm up) near y 29. It tilts down towards the far end.
  3. At y 43 its back is about 0.9 mm above the seat, and the header pin ends are about 4.0 mm above the jig board. That is below the 6 mm beams.
  4. Each beam runs along a whole row, so one pin is enough to break it. Both beams are broken and the nest sensor sees a board. The jig reports `loaded`, not `fault`.
  5. If the antenna rests on the USB funnel instead, the near end is higher and the far end lower. The result is the same.
  6. A start closes the clamp with up to 40 N on a tilted board standing on two steel pins. Only then do the seat switches fail to act.
- **Impact:** damage to a good board, the dowels or the spring pins. The table's "not both" is wrong for this case.
- **Root cause class:** not architectural. The sensors are the right kind but in the wrong place.
- **Remedy:** sense level at both ends before clamping, for example with beams across the rows near each end, set so that a board breaks all of them only when level at 1.8 mm. Otherwise add a sensor for the USB shell in its place. Correct the table.
- **Closure test:** for each board in all four orientations, calculate the resting position and every sensor. Only the right one gives `loaded`.
- **Type:** remainder of a round-1 finding.

### [P2-11] A golden-board run is refused because the golden board is due
- **Location:** section 6, "Proof"; section 7, `ready` reasons and the `POST /runs` table.
- **Violated invariant:** every "not ready" reason must have a way out.
- **Sequence:**
  1. After every restart or update, and after 8 hours or 200 boards, the golden board is due. `ready` is then false, with that reason.
  2. The operator places the golden board and sends `POST /runs` with `purpose: golden`.
  3. The table answers "`loaded`, not ready: 409 with the reasons". It makes no exception for `golden`.
- **Impact:** built as written, the jig can never test a board, starting with its first power-on. An improvised exception may let more through than intended.
- **Root cause class:** not architectural.
- **Remedy:** list which reasons block each purpose. A `golden` run must be allowed when the only reason is "golden board due", and still refused without a calibration or a package. Say how the jig knows that the board is a golden one, for example by its stored MAC.
- **Closure test:** walk from first power-on to the first production run with the table alone. A production board sent as `golden` is refused or fails.
- **Type:** new, in changed text.

### [P2-12] The golden comparison judges the supply and the room temperature, not the jig's measurement
- **Location:** section 6, "its readings may not move by more than 0.5%".
- **Violated invariant:** a check of the measurement must compare against something more stable than its limit.
- **Sequence:**
  1. VBUS on the golden board is the jig's own 5 V input, less the losses in the switch. It is not a property of that board. Another supply giving 5.10 V instead of 5.00 V moves it by 2%.
  2. "5V" follows VBUS, and also the diode, whose voltage falls by roughly 1 to 2 mV per °C. Over the stated 15 to 35 °C that is 20 to 40 mV, or 0.4 to 0.9% of 4.7 V.
  3. The converter may be perfect, yet the jig refuses to test. The reverse can also happen: a change of supply can hide a drift in the converter.
- **Impact:** production stops for no fault, with a misleading reason, and there is weak evidence for ±1% on two of the three rails.
- **Root cause class:** not architectural. The 0.5% rule was already in the round-1 text and I did not raise it then. It now blocks every shift and every restart, which makes it serious.
- **Remedy:** check the converter and dividers against a stable voltage reference in the jig, switched to each measuring input. Use the golden board for contacts, the test sequence and 3V3, with separate, wider limits for VBUS and 5V.
- **Closure test:** the check passes at 4.9 and 5.1 V input and at 15 and 35 °C, and fails when one divider is changed by 1%.
- **Type:** existing root cause, made blocking by the change.

### [P2-13] The contact check of the 5V pin measures the board's diode instead
- **Location:** section 6, contact table, row "5V, 3V3"; section 5, "Switched 3.3 kΩ load".
- **Violated invariant:** a contact failure must be told apart from a good contact.
- **Sequence:**
  1. The load adds about 1.42 mA to the 5V line. A pin at the 10 Ω limit then loses 14 mV.
  2. In step 2 EN is low, and I estimate that the board draws only 1 to 3 mA: its power light, a pull-up and the regulator. All of it passes through the feed diode.
  3. Adding 1.42 mA to so small a current raises the diode's own voltage by about 10 to 23 mV, by the ordinary diode law (about 60 mV for each tenfold current).
  4. A good board with a perfect contact therefore falls by about as much as the limit, or more. The row says the reading "must not fall by more than the pin allows".
- **Impact:** good boards rejected as `contact`, or a limit loosened until it proves little. 3V3 is not affected, because its regulator holds the rail.
- **Root cause class:** not architectural.
- **Remedy:** allow for the diode. Raise the limit to a pin resistance that the ±1% budget can still bear (50 Ω adds about 0.33%, and loses 71 mV in this check), or make the check in step 6, when the diode carries far more current. State the limit in millivolts, with the diode's share.
- **Closure test:** good boards of both types with 0 Ω pass, and with a resistor just above the stated limit fail, at 15 and 35 °C.
- **Type:** new, in changed text. The diode's exact curve must be measured; the datasheet text gives values only at 1 A and 3 A.

### [P2-14] Manual mode has no defined way to receive its batch settings
- **Location:** section 7, "The button uses the batch settings last sent", and the table of calls.
- **Violated invariant:** the default mode must work from the documented interface, and each result must carry the right release.
- **Sequence:**
  1. A start needs the expected type, the release and the purpose. In `manual` the Start button takes them from "the batch settings last sent".
  2. No call sends them. `POST /runs` carries such values, but it is the start for `robot` mode.
  3. On a new jig nothing has been sent, and `ready` has no reason for that.
  4. Later, old settings stay in force without notice. A new release of the same board type is then tested with the old package, gets the old final program, and is stored under the old release. The type check cannot see this. After a golden run, it is also unclear which purpose the next press uses.
- **Impact:** the default mode cannot be started by the text alone. A whole batch can be programmed and recorded as the wrong release (R31).
- **Root cause class:** not architectural.
- **Remedy:** add calls to read and set the batch (type, release, purpose), accepted only in `empty`. Show the batch on the LCD and in `GET /state`. Add "no batch set" to the reasons. Say whether the setting survives a restart, return the purpose to `production` after a golden run, and say what `POST /runs` answers in `manual`.
- **Closure test:** first-day walk in `manual`, a change of release, a golden run followed by a production board, and a restart. Each result has the right release and purpose.
- **Type:** new, in changed text.

### [P3-7] A `fault` can be cleared from a distance while someone is freeing the jig
- **Location:** section 7, `POST /fault/clear` with the right `run`, and "the drives move only on 'clear', and only with 'robot clear' closed".
- **Violated invariant:** after a stop, movement should begin only when someone at the machine permits it.
- **Sequence:** a drive jams and the state is `fault`. A person reaches in to release it by hand, as the text tells them to. The robot is away, so "robot clear" is closed. A client that retries automatically sends "clear", and the drives move. The text leaves keeping people out to the cell, but it also requires a hand release at the jig.
- **Impact:** a pinched hand, bounded by the 40 N limit and by the cell's own guards.
- **Root cause class:** not architectural.
- **Remedy:** after an emergency stop, a drive timeout or a hand release, accept "clear" only from a button at the jig. Remote clearing may remain for faults in which nothing has to move.
- **Closure test:** after a jam, a remote clear is refused, and the button at the jig works.
- **Type:** new, in changed text.

## 2. Invariant analysis

Attacks that failed:

- **Power on an unclamped board.** The clamp sensor cuts both feeds in hardware, and seating is checked before power.
- **Robot pulling against the plug.** The wired loop needs "plug back". Losing the loop reads as unsafe.
- **Released board taken for an empty jig.** Beams and nest sensor both still see it at 1.8 mm.
- **Upside-down board.** The header pins point up, so no beam is broken, and the state is `fault`.
- **Two supplies on one rail.** The feeds exclude each other, and the plug moves only with its feed off.
- **Repeated or competing starts.** One loading has one run, and loading numbers are never reused, also after a restart.
- **Restart in the middle of a test.** The result is `aborted` and the state `fault`, never `pass`.
- **Clamp opening before discharge.** The rails must be below 0.3 V first.
- **±1% budget.** The rows add to 0.57% and 0.56%. A sense pin of high resistance no longer shifts the zero. Step 2's VBUS at 0.76% follows from its stated 1.3 Ω and 10 mA.
- **Programmed boards in step 2.** With EN low the module draws microamperes, so the 100 mA limit does not reject them.
- **Limits at the edge.** 3V3 limits are narrowed to 3.16 and 3.45 V, which covers the measurement error.
- **Full storage and lost Wi-Fi.** Both end in a visible, recoverable condition.

## 3. Risks and next action

Residual risks below the finding bar:

- Confirm in the full datasheet that the chosen feed switch blocks reverse current while switched off. My search did not settle it for the TPS2553.
- A gripper that lowers a board slowly may stay in view of the nest sensor for more than 2 s and cause a `fault`. The time should start only when "robot clear" closes.
- A start sent before "robot clear" is closed is accepted and then ends in a drive timeout. Adding "robot not clear" to the reasons would be kinder.
- `PUT /calibration` is not limited to `empty`, as packages and firmware are.
- An empty jig with its lid closed has no defined state.
- The product's final program must report its version and type by serial. This is a new demand on that program and should be stated where it is specified.

**Next action:** correct the five P2 items in the text. P2-11 and P2-14 can be closed together by one first-day walk through the interface, and P2-12 and P2-13 by one revision of section 6. Then check those five items only.
