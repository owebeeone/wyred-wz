# WyredTestJigDesign — SAFETY-AXIS REVIEW, ROUND 3

**Review object:** `dev-docs/WyredTestJigDesign.md`, sha256 `525b53de4ceef067dd59b2f590197a0497fb0208a8afa9efeee6dceedef06117`, DRAFT, 27 December 2026, after the second correction round. With it, `dev-docs/WyredTestJigDesign-RemPlan-2.md`, sha256 `e2bcf10dc7f2421a57fa1c8984cbabbd92be74d32dab6e43a1854c641e2ebf28`
**Baseline:** workspace `/Volumes/projects/limbo/wyred-wz`, root HEAD `d677100b8cd9c7c5d5f5c12664069e737719fa2a`. Both documents are uncommitted and were read from the working tree. HEAD and both hashes were the same at the start and the end.
**Date:** 27 December 2026
**Axis:** Safety: what the text permits to go wrong. Independent, adversarial, read-only. The other axis's round-3 report was not seen or sought. Filed verbatim by the lane owner.

**Verdict: NO-GO** — all of my earlier findings are closed. Two new P2 findings in the changed text block. Neither is architectural, and each needs a few sentences or one small circuit rule. I pre-commit to GO on a revision that resolves P2-15 and P2-16 as specified.

---

## Prior-finding closure table

P1-1, P2-1 to P2-9 and P3-1 to P3-6 were closed in round 2. Nothing in the changed text reopens them.

| ID | Disposition claimed | Verified on the new text | Status |
|---|---|---|---|
| P2-10 (rest) board turned round | Two height feelers and two plungers | Computed below for both boards in four orientations. Only the right one gives `loaded` | **Closed** |
| P2-11 golden run refused | Table of reasons against purposes | "Golden board due" does not block a golden run. Calibration, package and storage reasons still do. The golden board is known by its MAC, and each purpose fails on the wrong kind of board | **Closed** |
| P2-12 golden comparison | Voltage reference; wider golden limits | 4.9 and 5.1 V both pass the golden limits. A divider 1% off exceeds the 0.3% limit. The way the reference is connected causes P2-15 | **Closed; new finding P2-15** |
| P2-13 5V contact check | Moved to step 5 at 50 mA or more | At half that current the diode adds 1.4 mV and a 1.7 Ω supply pin 2.4 mV. Together they stay below the 7 mV limit, and a 10 Ω pin gives 14 mV. The move leaves an open pin to be judged by step 2: P2-16 | **Closed; new finding P2-16** |
| P2-14 manual settings | `GET`, `PUT /batch` | Set only in `empty`, lost at a restart, always shown. A long press gives one golden run. `POST /runs` in `manual` is refused | **Closed** |
| P3-7 clearing from a distance | Button at the jig only, after an emergency stop, a drive timeout or a restart | Stated in "Clearing a fault" and in the call table | **Closed** |

**P2-10 in numbers.** Heights are of the board's back above its seat, in mm. The beam is 6.0 mm above the jig board. A turned board rests on the dowel tops (3.5 at y 2.2) and the plungers (1.8 at y 40).

| Orientation | Board | Header pin ends above the jig board | Beams | Near feeler, y 9.5 | Far feeler, y 42 | State |
|---|---|---|---|---|---|---|
| Right | C5, S31 | 4.9, all pins | both | 1.8 | 1.8 | `loaded` |
| Turned round | C5 | 6.4 to 4.7 along the row | both | **3.2** | 1.7 | `fault` |
| Turned round | S31 | 6.5 to 4.3 along the row | both | **3.2** | 1.7 | `fault` |
| Turned, antenna on the USB funnel | C5, S31 | higher at the near end | both | **about 4.7** | about 1.6 | `fault` |
| Upside down, holes on the dowels | C5, S31 | pins point up | none | any | any | `fault` |
| Upside down and turned | C5, S31 | pins point up | none | any | any | `fault` |

The near feeler is outside "resting" (1.0 to 2.6) by 0.6 mm, three times its resolution of 0.2 mm. The funnel case uses my estimate of its height.

## Changed-range analysis

| Changed part | Attack | Result |
|---|---|---|
| Plungers | Tipping; force; what they press on | An unclamped board lies level if its centre of mass is between y 14 and 40. My rough estimate for the S31 is y 31. Total force is 24 N, under the 40 N limit. The back is bare there, but see section 3 |
| Height feelers | Four orientations, two boards, seated and released | They separate all cases the table claims. Two stacked boards are left to the clamp, openly and before any power |
| Voltage reference | What the pins carry while it is connected | It drives 4.096 V onto open measuring pins while a board may arrive: **P2-15** |
| Contact checks | Worn, dirty and fully open pins | Worn pins are found. An open pin is reported as a bad board: **P2-16** |
| `releasing` state | Good run, failed run, stuck clamp, power loss, plug left in | Every run reaches `pass`, `fail` or `fault`. The stored verdict stands. No feed is on when the clamp opens |
| Reasons table | A way out for each reason, from first power-on | No reason blocks its own remedy |
| Clearing a fault | Remote clear with a hand in the jig; plug still in | Only the button works where a person may be involved. The plug goes back before the clamp opens |
| `/batch` | Stale release, restart, golden run followed by production | Old settings do not survive a restart, are visible, and the golden purpose lasts one run |

## 0. Evidence base

**Read this round:** the revised design from line 45 to the end, the second remediation plan, and the round-2 consistency report. The diff file was only counted, because I read the new text itself.

**Calculated (read-only Python)**
- The table for P2-10.
- Contact-check voltages.
- The charging time of the 3.3 V capacitors from a 4.096 V source: 44 µF in 18 ms at 10 mA, 7 ms at 25 mA.
- Distances from the plunger and feeler places to vias and bottom tracks in both saved layouts.

**Datasheet text search:** absolute maximum supply voltage of both modules, from the C5 datasheet (page 32) and the S31 datasheet (page 44). It is 3.6 V for each.

**Not verified:** the centre of mass, the diode's curve below 1 A, any reference part (none is named), and the spring pin's figures. No build or test was run.

## Problem, requirement provenance, and scope

- **Requested outcome:** unchanged. A1 to A7 still record the operator's words.
- **Additions this round:** the voltage reference, feelers, plungers, `releasing`, `/batch`, and the Start and Clear buttons. Each answers a round-2 finding, except the plungers. The remediation plan discloses those and gives their reason: without them a good board could tip.
- **Components:** all are parts of the jig board, bracket or tester firmware, which the scope names as new. No change to the ESP32 boards, AnchorSCAD or Espressif's libraries is required.
- **A new demand:** the product's final program must report its version and type. The document now says so openly.
- **Alternatives:** both remaining findings can be fixed with listed parts, or with a resistor or a changed switch position.
- **Conclusion:** no unauthorized expansion and no unsupported prerequisite.

## 1. Findings

### [P2-15] The reference check can put 4.096 V on the 3.3 V line of an arriving board
- **Location:** section 5, "Voltage reference, 4.096 V, 0.1%, switched to the three measuring inputs while the nest is empty"; section 6, "Automatically, before every board, nest empty".
- **Violated invariant:** nothing may drive a board that has no power, and no line may exceed its limit. Section 5 itself says that the jig drives no signal then, "except the test source of step 1".
- **Sequence:**
  1. The nest is empty and the check runs by itself. The three measuring inputs are joined to their spring pins, so the 5V, 3V3 and VBUS pins stand at 4.096 V.
  2. "Safe to enter" depends only on the clamp and plug switches. It stays closed during the check, so the robot, or a person, may set a board down at that moment.
  3. The nest sensor sees a board from 20 mm up. A dropped board covers that distance in about 60 ms. Only software could disconnect the reference in time, and no such rule or limit is given.
  4. The board touches the pins with 4.096 V on 3V3. Both modules allow at most 3.6 V.
- **Limits of this evidence:** the result depends on how much current the reference can give, which the text does not state. A small source may sag under the board's load, but 10 to 25 mA charges the 44 µF in some 10 ms.
- **Impact:** possible hidden damage to good boards, and power fed backwards through the board's regulator.
- **Root cause class:** not architectural. The reference is the right idea; its connection is unsafe.
- **Remedy:** switch each measuring input between its spring pin and the reference, breaking before making, so that the reference can never reach a pin. If it must share the line, limit it by a resistor so that a board cannot be harmed, and correct for that resistor. Correct the rule in section 5.
- **Closure test:** with the reference on and a board pressed onto the pins, no pad receives more than 0.3 V or 1 mA from the jig. The circuit shows this without relying on software.
- **Type:** new, in changed text.

### [P2-16] A spring pin that makes no contact is reported as a bad board
- **Location:** section 6, "Every contact is checked on every board. A failure is reported as `contact`, not as a bad board"; section 9, steps 1, 2 and 5.
- **Violated invariant:** a fault of the jig must not be reported as a fault of the board.
- **Sequence:**
  1. The 3V3 pin is stuck or broken and does not touch its pad.
  2. Step 1 reads about 0.2 V, which the text gives as the reading of an open rail. A good rail also reads high. The step passes.
  3. Step 2 reads 0 V on 3V3. That is outside the limits, so the run fails with "Diode, regulator, wrong parts".
  4. "Any failure" ends the test. Step 5, which now holds the 5V and 3V3 contact checks, never runs. The same happens for an open 5V pin.
  5. An open VBUS pin gives a good VBUS reading on the jig's side, no current, and 0 V on the other two. It is reported in the same way, because its check is in step 6.
- **Impact:** in a robot cell, one broken pin sends every following good board to the fail tray, each with a stored result that blames its parts. The golden board may not be due for 200 boards.
- **Root cause class:** not architectural. It follows from moving the check from step 2 to step 5, and for VBUS it existed before.
- **Remedy:** find open pins in step 1, by the time the capacitors take to charge: a connected rail rises over some milliseconds, an open one at once. Otherwise, state that a rail near 0 V in step 2 without a matching current is reported as `contact or rail missing`. In either case, make the jig not ready after a few such failures in a row.
- **Closure test:** with each of the VBUS, 5V, 3V3 and GND pins disconnected in turn, a good board gives `contact`. A board with its diode or regulator removed does not.
- **Type:** new, caused in part by the change.

## 2. Invariant analysis

Attacks that failed:

- **Turned, upside-down and tilted boards.** None gives `loaded`. The figures are in the closure table.
- **Plungers hiding a wrong position.** They hold the far end at 1.8 mm, and the near feeler still reads 3.2 mm.
- **Power on two stacked boards.** The clamp cannot reach "closed", and both feelers must read "seated" first.
- **Clamp opening read as a fault.** `releasing` expects it. A clamp opened during `testing` still aborts the run.
- **Verdict lost or changed after storage.** Power loss, a stuck clamp and an emergency stop in `releasing` all keep the stored result.
- **Golden board used to pass production, or the reverse.** The MAC check fails both.
- **Jig unable to start on its first day.** Calibration, package, batch, golden run and first board follow without a loop.
- **Remote clear during a jam.** Refused with 409.
- **Contact check hidden by the diode.** At the step 5 load, good and bad contacts are 1 to 4 mV and 14 mV.
- **VBUS in step 2.** 10 mA through 1.7 Ω adds 0.34%, and 0.83% in all is still inside ±1%.
- **Supply or temperature stopping production.** The converter check no longer depends on either.

## 3. Risks and next action

Residual risks below the finding bar:

- On the S31, the plunger at (17.5, 40) presses 0.5 mm from the middle of a serial track, through the solder mask only. A plastic tip would avoid wear on it over repeated tests.
- The notch leaves about 1.2 mm of guide board between its edge and the dowel holes. The plug's push and pull act on those dowels. Watch them for cracks and wear.
- The mode is set "by a switch at the jig" in one place and "by the serial connector" in another.
- The text does not say how a golden board's stored values are first obtained, nor whether a golden run with step 8 skipped has "passed all steps".
- A feeler that is stuck while the nest is empty has no row in the sensor table. It should make the jig not ready.
- That the feed switch blocks reverse current while off is still to be confirmed, as the document says.
- The spring pin, the force on the module's can and the plug's size remain open in section 10.

**Next action:** this was the last correction round the process allows by itself, so the operator decides. I recommend one short, authorized correction of P2-15 and P2-16 and a check of those two items only. If the document is instead accepted as a draft, both must be listed as open conditions before the jig board's circuit is drawn.
