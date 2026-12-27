# Test jig design: what was done about the review findings

*27 December 2026. Covers round 1: [consistency](./WyredTestJigDesign-ReviewConsistency.md) (C, seven blocking) and
[safety](./WyredTestJigDesign-ReviewSafety.md) (S, eleven blocking). Reviewed version: sha256 `69deed39…1578d226a`.
All findings are accepted; none is disputed. They are fixed in one revision of
[WyredTestJigDesign.md](./WyredTestJigDesign.md). A finding is closed only when its reviewer says so.*

**Found by both, independently:** the clamp deadlock, the missing plug interlock, VBUS under load, the short test without a
circuit, the unclear start, results that nothing confirms, the light, the JTAG pads, and the board upside down.

| Finding | Done | Where | Test on paper |
|---|---|---|---|
| S P1-1, C P2-5 plug | Two plug switches; "plug back" is wired into "safe to enter" and needed for `empty`, `pass`, `fail`. Hand lever and robot exclude each other; without a drive, step 8 is skipped and said so | 7, 8 | State and event tables |
| S P2-1, C P2-1 deadlock | "Resting" and "seated" are separate, with separate sensors | 7 Sensors | Sensor table, heights of section 4 |
| S P2-2 abnormal events | Table of every state against every event; hardware interlock; drives hold without power; loops open when a wire breaks | 5, 7 | Event table has no blank |
| S P2-3, C P2-6 start | One start. A loading number that is never reused replaces the key; expected type is required | 7 Interface | `POST /runs` table |
| S P2-4, C P3-3 missing calls | Confirm, list, stop, clear, packages, calibration, firmware; `ready` with reasons; silent time | 7 Interface | Walk through a first day |
| S P2-5 program loading | Certificates with two rights, signed packages, only in `empty`, two versions with return | 7 | Same |
| S P2-6, C P2-2 short test | Test source 0.2 V behind 100 Ω, on all three rails | 5, 9 | Step 1: 20 Ω reads 33 mV |
| C P2-4 power | Two feeds that exclude each other, two limits, EN low at 100 mA | 5, 9 | Feed column of section 9 |
| S P2-7 dirty pins | Dividers return to the jig's ground; sense ground is measured and subtracted; every contact checked on every board | 6 | 10 Ω is in the error table |
| S P2-8, C P2-3 VBUS | Table of valid rails by step; VBUS under load only by the plug; every reading is marked | 6 | Every "valid" is 0.8% or better |
| S P2-9, C P3-4 light | Claims only the signal; both lights "not covered" | 9 | - |
| S P2-10, C P3-2 upside down | Claim corrected; header beams and a nest sensor reject it | 3, 7 | Sensor table |
| C P2-7 release | Board release and source stamp in every result | 7 | - |
| S P3-1 golden board | Refuses without calibration or a recent golden board; source of time | 6, 7 | - |
| S P3-2 order of contact | Table of heights; walls act first | 3 | 9 mm is above 8.5 mm |
| S P3-3 JTAG pads | Tested in step 5 as ordinary pins | 9 | - |
| S P3-4 final program | Restarted, and must report version and type | 9 | - |
| S P3-5 JTAG connector, eFuses | Connector removed; the jig never burns an eFuse | 5 | - |
| S P3-6 static electricity | Earthing, dissipative surfaces, surge diodes | 5 | - |
| C P3-1 clamp place | From the overlap of both cans | 8 | y 42.4 lies on both |
| C P3-5 manual mode | Two modes; manual is the default | 7, 8 | - |

**Changed beyond the findings:** the board now lies on the guide board by its bare back, and not on the plastic of its headers.
The header plastic left no room for seat switches or for slots with enough clearance. Spacers are 10 mm instead of 8, and the
spring pins stick out 1.5 mm below instead of 1.0, so the pins are still pressed in by 1.8 mm.
