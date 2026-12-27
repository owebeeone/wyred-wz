# Test jig design: what was done about the third review

*27 December 2026. Covers round 3: [safety](./WyredTestJigDesign-ReviewSafety-3.md) (S, NO-GO, two blocking) and
[consistency](./WyredTestJigDesign-ReviewConsistency-3.md) (C, GO, four not blocking). Reviewed version: sha256 `525b53de…def06117`.
Neither reviewer called a finding architectural. The owner approved this third correction on 27 December 2026.*

| Finding | Done | Where | Test on paper |
|---|---|---|---|
| S P2-15 reference on the spring pins | A changeover relay in each measuring line joins it to the pin **or** the reference. The rule about unpowered boards is corrected | 5, 6 | Reference on, board on the pins: the pins are open. No program can change that |
| S P2-16 open pin blamed on the board | Step 1 finds open 5V and 3V3 pins by the charging of the board's capacitors. Open VBUS is told from a missing diode by the plug, or named as either. Contact failures do not judge the board. Three in a row stop the jig | 6, 7, 9 | Table below |
| C R3-P3-1 golden run without step 8 | "All steps that this mode performs"; the skipped step is in the result | 6 | - |
| C R3-P3-2 feelers without a circuit | Magnet and linear Hall sensor on the S3's own converter; set on gauges | 5, 6, 7 | - |
| C R3-P3-3 first values | `POST /calibration/measure`, and the purpose `enrol`, which never gives `pass` | 6, 7 | Order at the end of section 6 |
| C R3-P3-4 closed lid | A row of its own: `empty`, not ready | 7 | Sensor table |

| Good board, but this pin is open | Found in | Reported |
|---|---|---|
| Either GND | 1 | `contact` |
| 5V or 3V3 | 1 | `contact` |
| VBUS | 2 | `contact` with the plug; `VBUS contact or diode` without |

| Pins good, but this part is missing | Found in | Reported |
|---|---|---|
| Feed diode | 2 | Board fault with the plug; `VBUS contact or diode` without |
| Regulator | 2 | Board fault: 0 V on 3V3, contact proven |

**One limit remains, and the design says so.** The safety review asked that a board without its diode is never reported as `contact`. VBUS
has no capacitor on these boards, so without the plug the two cases cannot be told apart from the pads. The reviewer's own
second remedy, a combined reason and a stop after several in a row, covers that case.

**From the remaining risks:** a stuck feeler, plastic plunger tips, inspection at the notch, the mode set only by its switch, and three
new entries in section 10. The far feeler moved from y 42 to y 36, because it was only 2 mm from a plunger.
