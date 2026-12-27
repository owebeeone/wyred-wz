# Test jig design: what was done about the fourth review

*27 December 2026. Covers round 4: [safety](./WyredTestJigDesign-ReviewSafety-4.md) (NO-GO, two blocking, none architectural). Reviewed
version: sha256 `133c9f68…8d5c42df`. That review closed both blockers of round 3 and accepted the limit about VBUS and the diode.
[Round 5](./WyredTestJigDesign-ReviewSafety-5.md) closed all
four findings below and gave GO.*

| Finding | Done | Where |
|---|---|---|
| P2-17 three failed enrolments lock a new jig | Three failures do not block `enrol` or `golden`; no Clear needed; the count survives a restart; the golden run is of the same type | 7 States |
| P2-18 a gauge in the nest is a `fault` | New state `service`, entered at the jig only: no feed, no drive, no run, sensors not judged | 6, 7 |
| P3-8 limit of the open-pin test | Share of the open-line value, 0.19 V; 55% for 5V, 25% for 3V3; a low rail in step 2 is "contact or board" | 6 |
| P3-9 plug used in step 2 | Own step 2a; the event table and the lever request allow it | 6, 7, 9 |

**From the remaining risks:** the first matching sensor row counts; the robot must read `board judged`; a row for a stuck relay; `enrolled`
after `releasing`; the right for `enrol` in `/batch`; the place of the test loops; relays for small currents.
