# Test jig design: what was done about the second review

*27 December 2026. Covers round 2: [consistency](./WyredTestJigDesign-ReviewConsistency-2.md) (C, five blocking) and
[safety](./WyredTestJigDesign-ReviewSafety-2.md) (S, five blocking). Reviewed version: sha256 `fea7d632…58e0618`. All findings are
accepted. No reviewer called any of them architectural. One revision of [WyredTestJigDesign.md](./WyredTestJigDesign.md)
fixes them. This is the second and last correction round that the review process allows by itself.*

**Found by both, independently:** the refused golden run, the contact check that measured the diode, and the missing settings for
manual mode. **They differed** on a board turned round: consistency closed it, safety did not. Safety was right, because one end
of the tilted board hangs low enough to break the beams.

| Finding | Done | Where | Test on paper |
|---|---|---|---|
| S P2-10 board turned round | Two height feelers, near each end, replace the seat switches. The near one reads 3.2 mm where 1.0 to 2.6 is allowed | 3, 7 Sensors | Sensor table, one row per situation |
| S P2-11, C R2-P2-2 golden run refused | Table of reasons against purposes; "golden board due" does not block a golden run. The board is known by its MAC | 6, 7 States | From first power-on to the first board |
| S P2-12 golden comparison | A voltage reference in the jig checks converter and dividers before every board. The golden board's limits allow for supply and temperature | 5, 6 | 4.9 to 5.1 V passes; a divider 1% off fails the 0.3% limit |
| S P2-13, C R2-P2-5 5V contact | Checked in step 5 at a steady load of 50 mA or more, limits 7 and 5 mV | 6, 9 | Good about 1 mV, bad 14 mV |
| S P2-14, C R2-P2-4 manual settings | `GET`, `PUT /batch`; lost at a restart; shown on the LCD; long press for a golden run, once | 7 Interface | First day, same section |
| C R2-P2-1 good run ends in `fault` | New state `releasing`, entered when the result is stored | 7 States | Good and failed run through both tables |
| C R2-P2-3 manual order | Board in, lid closed, Start; the LCD asks for the lever in step 8 | 7 Two modes | Same |
| S P3-7 clearing from a distance | After an emergency stop, a stuck drive or a restart, only the button at the jig clears | 7 | - |
| C R2-P3-1 manual without network | Clear button; verdict shown before the lid is opened | 5, 7 | - |
| C R2-P3-2 two boards | Claim removed; the clamp finds them, before any power | 7 Sensors | - |
| C R2-P3-3 funnel below the shelf | Notch in the guide board; the overlap check covers the jig's own parts and the plug's path | 4, 8 | - |

**From the reviewers' remaining risks:** 3V3 limit 3.44 V; VBUS pin bound 1.7 Ω, so 0.83%; the nest sensor's time starts when the
robot is clear; "robot clear" is a reason for not being ready; calibration only in `empty`; how a new jig is first set up;
the demand on the final program; blocking of the feed switch while off is marked as to be confirmed.

**Changed beyond the findings:** two plain spring plungers under the module. An unclamped board would otherwise tip towards the heavy
module, and the height feelers would reject good boards. Where the centre of mass lies is an estimate.
