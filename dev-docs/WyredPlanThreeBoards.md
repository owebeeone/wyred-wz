# Wyred plan — three boards, intent to working hardware

*Status: DRAFT for Gianni's review, 2026-12-26. Plan only; nothing here is
built. Phases are milestones. Steps have one goal each and aim for under 500
LOC. The board choice was made by Gianni on 2026-12-26; everything marked
"proposed" is open to change.*

## 1. Goal

Take three real, differently shaped boards from wyred intent to fabricated,
measured hardware, and fix whatever wyred is missing along the way in a form
that is visibly generic.

| Board | Why it is in the set | In wyred today | Source and licence |
|---|---|---|---|
| **RP2040** (Easyduino, Pico-style) | Bare-chip digital board; new to wyred, so it tests authoring | No | `wyred-t9y/view/easyduino/Raspberry Pi Pico 2040`, CERN-OHL-P-2.0 |
| **Watchy v3** | Constrained layout, battery, radio | Yes, 82 components | `wyred-t9y/view/watchy`, MIT |
| **MPPT 2420 HC** | High-current power conversion | Yes, 169 components | `wyred-t9y/view/libre-solar-mppt-2420-hc`, CERN-OHL-W-2.0 |

Three boards are used so that a fix cannot quietly become a fix for one
product. The smaller **MPPT 1210 HUS** is held out (proposed): nobody designs
against it, and it is used once, in Phase 7, to test whether the changes
generalised.

All three are existing designs. Success proves the *process*. It does not prove
wyred on a design with no reference board; that is a separate follow-on (§9).

## 2. Scope

**May change:** `wyred-kicad`, `wyred-parts`, `wyred-examples`, and planning
documents in `dev-docs/`.

**May change only under the rule in §3:** `wyred`, `wyred-harness`,
`wyred-bench`. `wyred-contract` changes only through an accepted proposal.

**Reference only, never edited:** `wyred-t9y`, `wyred-klibs`, `elecscad`, and
Gyldan. Gaps found in Gyldan are recorded for its own workspace.

**Out of scope:** autorouting, a constraint solver, live stock or price lookup,
`wyred-ui`, `wyred-agent`, 3D rung 2, thermal and high-speed research, writing
product firmware, and certification for sale.

## 3. The generic-change rule (proposed)

1. A change to the engine, harness, bench tool or contract needs evidence from
   **at least two of the three boards**. Otherwise it goes in that board's part
   library or data files.
2. Exception: a plain defect, where existing documented behaviour is wrong, may
   be fixed on evidence from one board.
3. Every such change gets a row in `dev-docs/ThreeBoardChangeLedger.md` (created
   with the first change): the general problem, which boards show it, where the
   fix went, and the test that covers it.
4. The reason given in code and docs is the general problem, never "needed for
   Watchy". Board names do not appear in new engine, exporter or checker code.
5. Discoveries that no board needs are recorded in the ledger as findings, not
   implemented.

## 4. Starting evidence (measured 2026-12-26)

- `run_gate.py` passes end to end on 20 artifacts, including the KiCad
  round-trip on all 18 netlists.
- **The round-trip does not test real footprints.** `boardbuild.py` creates one
  pad per declared pin, so a wrong package still passes.
- Comparing wyred pin names with the pads on the real boards: Watchy matches on
  80 of 82 components, MPPT on 159 of 169. All twelve mismatches are mechanical
  or unused pads that the footprint does not number the way wyred does: two
  connector shields or mounts (`J1`, `J2`), four transistor tabs (`Q1`, `Q2`,
  `Q3`, `Q7`), three no-connect pins (`D3`, `D5`, `D9`) and three fiducials.
- **Footprints:** the exporter already accepts a per-component footprint map
  (EXPORT.md §7), so no contract change is needed to use real ones. Project-local
  footprints absent from the KiCad 10 library: 14 distinct on Watchy, 23 on
  MPPT. On the RP2040 board they are the flash chip, the buttons and the
  test pads.
- **Part numbers:** the RP2040 board has LCSC codes for everything except its
  mounting holes, pin headers and test pads.
  The MPPT parts list has a part number on 42 of 62 lines. Watchy's supplier
  column is empty on all 49 lines.
- **Fab export works on all three originals, but none is DRC-clean** under KiCad
  10.0.4:

| Original | DRC findings | Errors among them |
|---|---|---|
| RP2040 | 5 | 4 (hole clearance) |
| Watchy | 307 | 16; also 86 library warnings |
| MPPT 2420 | 268 | 44; also 172 library warnings |

  The Watchy and MPPT runs used partial project copies and older-format files,
  so some findings may come from the setup. Step 3.2 settles that.
- **Known data problems:** Watchy `R12` has the value "TBD" (40 MHz crystal
  damping). MPPT `C1`/`C2` are 390 µF on the board but 560 µF in the parts list
  and schematic. Each needs a decision before ordering.

## 5. The parts database

Everything known about a real part lives in one place, in `wyred-parts`, and is
reused by every board. Without it, pinouts, footprints and order codes would be
scattered through each board's code.

**Form:** one JSON file per part, in git, under
`db/components/<maker>/<prefix>/<part number>.json`, checked against a schema. The
lookup index can be GyldanDB or plain memory, behind one interface. Details:
[WyredPartsDatabaseDesign.md](./WyredPartsDatabaseDesign.md); what Gyldan would
need: [GyldanGapsFromWyredParts.md](./GyldanGapsFromWyredParts.md).

| Each part records | Purpose |
|---|---|
| Manufacturer and exact part number; generic passives by value, size and rating | Identity |
| Pin table: number, name, electrical role | Wiring, and the pin-to-pad check |
| Package, footprint and any mechanical-pad aliases | A board that fits |
| Voltage, current and temperature limits | Ratings review, especially MPPT |
| Supplier codes and approved substitutes | Ordering |
| Datasheet link, revision and file hash | Evidence |
| Where each fact came from, and its licence | Trust and reuse |
| Review state: imported, checked against datasheet, proven on hardware | What may be ordered |

Rules:

- **Imported is not trusted.** Data taken from KiCad or a reference board starts
  as "imported". Only parts checked against the datasheet may go into an order.
- **No board names in part facts.** Boards refer to parts; parts do not refer to
  boards. Which boards use a part is computed.
- **No live price or stock.** Those are looked up when ordering, not stored as
  facts.
- `wyred-kicad` never imports `wyred-parts`. The database exports a footprint map
  and a sourcing file, and the exporter reads those from disk.

The change ledger (§3) is a separate record: it says why the *tools* changed, not
what a part is.

## 6. Phases

### Phase 1 — Parts database and real footprints (foundation)

*Milestone: a wyred netlist becomes a KiCad board file with real packages drawn
from the database, and a wrong package or pin is caught automatically.*

| Step | Goal | Repo | Est. LOC |
|---|---|---|---|
| 1.1 | **Built 2026-12-26, uncommitted.** Database schema, validator and loader, with bad entries that must be rejected | `wyred-parts` | 350 |
| 1.2 | **Built 2026-12-26, uncommitted.** Harvest tool: read a reference `.kicad_pcb`, write footprint assignments and pad lists to a file, and extract its project-local footprints into a git-ignored directory, with source and licence recorded | `wyred-kicad` | 350 |
| 1.3 | **Built 2026-12-26, uncommitted.** Importer: turn harvested files, KiCad symbols and the shipped parts lists into "imported" entries for all three boards; export the footprint map | `wyred-parts` | 450 |
| 1.4 | Pin-to-pad checker: every netlist pin must exist on the chosen footprint. Unnumbered mechanical pads need an explicit, recorded alias, never a silent pass | `wyred-kicad` | 350 |
| 1.5 | Board builder that loads the real footprints instead of synthesized pads. The existing synthesized round-trip stays as it is | `wyred-kicad` | 400 |
| 1.6 | Wire 1.4 into `run_gate.py` for Watchy and MPPT, with deliberately wrong fixtures (missing pad, swapped package) that must fail every run | `wyred-examples` | 250 |
| 1.7 | **Built 2026-12-26, uncommitted.** Load the database into GyldanDB and provide lookup by part number, supplier code and need. Optional: no check may depend on it | `wyred-parts` | 300 |

Limit to state plainly: the checker proves a pin *number* exists. It cannot prove
that pin 3 really is the enable pin. That remains a datasheet check (step 2.4).

### Phase 2 — RP2040 described in wyred

*Milestone: the RP2040 board is authored as intent and its netlist agrees with
the real board. Can run in parallel with Phase 1; step 2.1 needs 1.1.*

| Step | Goal | Repo | Est. LOC |
|---|---|---|---|
| 2.1 | Database entries and part builders: RP2040, QSPI flash, 3.3 V regulator, USB-C, crystal, headers, buttons. Builders take pins from the database. Reusable parts go in `wyred-parts`; board-only circuits stay beside the board | `wyred-parts`, `wyred-examples` | 500 |
| 2.2 | The board's intent, plus a test plan: 3.3 V and 1.1 V rails, supply current | `wyred-examples` | 200 |
| 2.3 | Agreement check against the real board, same form as `watchy_agreement.py`, gate-wired. Target: identical connectivity on all shared pins; every absent component listed | `wyred-examples` | 300 |
| 2.4 | Pinout review: each chip's pins compared with its datasheet by someone who did not write the entry; this moves it to "checked against datasheet" | `wyred-parts` | docs |

Write 2.1 and 2.2 from the datasheets and schematic *before* running 2.3, and
record the first-run disagreements. That number is the best evidence available
on how wyred behaves for a genuinely new design.

The new board joins the corpus without becoming a contract golden, following the
`watchy_v1_bench` precedent.

### Phase 3 — Orderable output

*Milestone: a complete manufacturing pack that a fab and assembler can use.
Steps are independent of each other.*

| Step | Goal | Repo | Est. LOC |
|---|---|---|---|
| 3.1 | Order-ready parts list from the database's sourcing export. Missing or unchecked parts fail; "do not fit" is explicit. Kept as a side file, so no contract change | `wyred-parts`, `wyred-kicad` | 350 |
| 3.2 | DRC comparison: findings on our board against findings on the original, from complete project copies. New errors fail; inherited errors are listed and each accepted or fixed by a person | `wyred-kicad` | 300 |
| 3.3 | Release bundle: fab files, parts list, placement file, licence notices, source revisions and hashes in one manifest | `wyred-kicad` | 250 |

### Phase 4 — Build the RP2040 board

*Milestone: first wyred-derived board working on the bench. Needs Phases 1–3.*

| Step | Goal | Owner | Est. LOC |
|---|---|---|---|
| 4.1 | Layout transfer: copy outline, placement, tracks, vias and copper areas from the original onto the wyred-built board, matching nets by pad. Fail if any connection differs | agent, `wyred-kicad` | 450 |
| 4.2 | Release bundle and pre-order review: DRC comparison, pinout review and parts list all closed | agent, then Gianni | — |
| 4.3 | **Order boards and parts** (spends money) | Gianni | — |
| 4.4 | Bring-up on a current-limited supply, then record measurements and run `wyred-bench` | Gianni | — |
| 4.5 | Gate-wire the measured record; log every deficiency in the ledger | agent, `wyred-examples` | 200 |

Layout transfer reuses finished work and isolates wyred's own errors from layout
errors. It works only while the parts and packages match the original.

### Phase 5 — Watchy

*Milestone: the same tools build a dense wireless board without
Watchy-specific changes to them.*

- **5.1** Source every part, since the original lists none. Resolve `R12`.
  Confirm the display, vibration motor and battery can still be bought.
- **5.2** Run Phase 1, 3 and 4 tools unchanged. Each change they need goes
  through §3.
- **5.3** Extend the existing Watchy bench plan as needed, including battery
  charging current and an explicit radio check. The board uses a **bare ESP32-S3
  and an antenna on the board itself**, not a ready-made module, so the antenna
  copper and layer stack must be kept exactly.
- **5.4** Order, bring up with the upstream firmware, measure, record.

### Phase 6 — MPPT 2420 HC

*Milestone: a power board passes low-energy bench tests. Last because mistakes
here can cause fire or injury.*

- **6.1** Complete sourcing for the 20 lines without a part number. Decide
  `C1`/`C2` from the voltage and ripple requirements, not by picking a file.
- **6.2** Check voltage and current ratings of every power-path part. Wyred does
  not check these today; if a general ratings check is justified by two boards,
  propose it, otherwise do it as a recorded review.
- **6.3** Independent review by someone experienced in power electronics
  **before ordering**.
- **6.4** Staged bring-up: logic supply only; then low-voltage, current-limited
  power; then rising load. No solar panel or battery until each earlier stage has
  passed and been recorded.
- **6.5** If a modified version is distributed, meet the CERN-OHL-W source
  sharing terms.

### Phase 7 — Did it generalise?

*Milestone: an evidence-based answer, not an impression.*

- **7.1** Encode the held-out MPPT 1210 HUS and take it to a release bundle, with
  the engine and tools frozen. No hardware build.
- **7.2** Report what broke, how many ledger changes were used by one, two or
  three boards, and which should be moved out of the engine.

## 7. Order and parallel work

```text
Phase 1 (parts)   ────┐
Phase 2 (RP2040)  ────┼─► Phase 4 ─► Phase 5 ─► Phase 6 ─► Phase 7
Phase 3 (ordering) ───┘
```

Step 1.1 comes first. After it, Phases 1, 2 and 3 can run at the same time, except
that 1.3 needs 1.2, 1.6 needs 1.4, and 3.1 needs entries from 1.3. Only
one agent at a time edits `run_gate.py` or anything in `wyred/src/wyred/`.
Sourcing for Watchy and MPPT (5.1, 6.1) can start any time after 3.1.

## 8. Rules for every step

- `run_gate.py` stays green and existing goldens stay byte-identical.
- Repo boundaries hold: no imports across them; tools meet at files on disk.
- Every new check ships with a failing example that must fail on every run.
- Agents do not commit, order, or publish. Gianni does, or says so explicitly.
- Original licence notices travel with any reused footprint or layout.

## 9. Done, and what comes after

The programme is done when all three boards have a recorded measurement that
passes their test plan, and the Phase 7 report exists.

Follow-on, not part of this plan: one genuinely new product designed forward in
wyred, with a layout made from scratch.

## 10. Decisions for Gianni

1. **Approve the two-board rule** in §3, including the single-board defect
   exception.
2. **How far to take the MPPT.** Proposed: full build with the review in 6.3. The
   cheaper option is to stop at the release bundle.
3. **Reuse layouts or redo them.** Proposed: reuse the originals for these three,
   and make a layout from scratch only for the follow-on product.
4. **Parts database master copy.** Files in git, with Gyldan as a replaceable index.
5. **Hold out the MPPT 1210** and do not look at it until Phase 7.
