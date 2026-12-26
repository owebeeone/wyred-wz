# Wyred parts database — design

*Status: DRAFT, 2026-12-26. Built in `wyred-parts` and `wyred-kicad`,
uncommitted. Plan: WyredPlanThreeBoards.md.*

**"Good to go" (agreed 2026-12-26):** every part on the three boards is imported,
each points at a concept, and each can be found by concept, including narrower
concepts, and by need.

## 1. Purpose

One place for everything known about each real part, usable by every board, in
which it is always clear what has been checked and what has only been copied.

## 2. Object model

The records are objects with typed references, so they fit both files and GyldanDB.

```text
Part ──footprint──► Footprint          Component is a Part: maker + part number
  ├── pins                             Generic is a Part: kind + package + value
  ├── limits                             (e.g. any 5.1k 0402 resistor)
  ├── suppliers
  ├── substitutes ──► Part
  ├── evidence ──► Source              Component ──maker──► Maker
  └── kind ──► Concept ──parents──► Concept
```

Parts never refer to boards. Which boards use a part is computed.

## 3. Folder structure

```text
wyred-parts/db/
  makers.json                                      manufacturer names
  sources.json                                     where facts came from, licences
  concepts.json                                    the concept graph
  components/<maker>/<prefix>/<part number>.json   components/torex/xc/xc6206p332mr.json
  generics/<kind>/<package>/<value>.json           generics/resistor/0402/5.1k.json
  footprints/<library>/<name>.json                 footprints/package_to_sot_smd/sot-23-3.json
```

- **Manufacturer, then part number.** Categories such as "regulator" are a concept
  (§6), not a folder, so nobody has to argue about where a part belongs.
- **The prefix folder keeps directories small** and is computed, never chosen:

| Rule, in order | Example | Folder |
|---|---|---|
| Logic family: optional letters, 54 or 74, letters | `74HCT595`, `SN74HC595DR` | `74hct`, `sn74hc` |
| Leading digits and letters | `LM317`, `1N4148`, `STM32G431` | `lm`, `1n`, `stm` |
| No letters: first four characters | `532610271` | `5326` |

- **Ids leave the prefix out:** the regulator above is `torex/xc6206p332mr`. The
  prefix rule can change by moving files, without breaking a reference.
- **Names are lower case**, because macOS and Windows treat `LM317` and `lm317` as
  the same file and Linux does not.
- Folders called `parts/`, `lib/` or `build/` are ignored by this repository's
  `.gitignore`, so records there would never be saved. The layout avoids them and
  a test confirms that git ignores no record.

A very common prefix from one maker can still grow large. If one passes about a
thousand files, change the rule in `layout.py` and move the files.

## 4. Trust

| State | Meaning | May be ordered |
|---|---|---|
| `imported` | Copied from KiCad, a board or a parts list. Nobody has checked it | No |
| `checked` | A named person compared it with the datasheet, whose revision and hash are recorded | Yes |
| `proven` | Also confirmed by a recorded measurement | Yes |

A review stores a hash of the facts it covered. Any later edit makes the review
stale, and the check fails until someone reviews it again. The order gate itself
is step 3.1 of the plan.

Every section states its source. Datasheets are linked and hashed, not copied.

## 5. What the checker guarantees

Nineteen finding codes, listed in `wyred-parts/docs/database.md`. The important
ones: every pin reaches a pad that exists on the footprint, or says why it has
none; every pad is accounted for; no two parts claim the same supplier code; each
file is where the rule says; and every source, maker, footprint and substitute
exists.

It cannot tell whether a recorded fact is *true*. That is what review is for.

## 6. The concept graph

`concepts.json` says what kinds of part exist. Each concept names its broader
concepts, and each part points at the narrowest one that fits:

```text
voltage_regulator
  ├── linear_regulator ───── ldo_regulator
  └── switching_regulator ── buck_regulator
```

Asking for a `voltage_regulator` returns LDOs and buck converters. Asking for an
`ldo_regulator` returns only LDOs. A concept may have several parents: an
accelerometer is both a sensor and an integrated circuit.

| Question | Where the answer lives |
|---|---|
| What is it? | The concept graph |
| Does it fit? | Limits on the part, such as output voltage |
| Which should I prefer? | **Not built.** Expert rules (ripple-down rules), as a separate layer |

Expert rules were discussed on 2026-12-26 and need their own design. They would
narrow or rank candidates and never override a limit.

## 7. Finding a part

The rest of wyred uses one small interface, `wyred_parts.find`, which asks in
wyred's terms: by number, by supplier code, by kind and by need. Behind it is an
index rebuilt from the files.

- **Files in git are the master copy.** They can be reviewed and merged, and
  need no database to read.
- **Gyldan is one index.** A plain in-memory scan is the default. Replacing Gyldan
  means writing one module with four methods. The Gyldan module is throwaway:
  improvements to Gyldan should make it unnecessary.
- **The tests ask every index the same questions** and require the same answers.

A search by need returns two lists: parts that fit, and parts that **might** fit
because a limit was never recorded. The second list is never dropped silently.

## 8. Importing a board

1. `wyred_kicad.harvest` reads a board, its schematic and its parts list, and
   writes neutral facts to a git-ignored folder.
2. `imports/<board>.json` holds the decisions: which real part each value means.
3. `wyred_parts.importer` combines them into records, plus
   `imports/<board>.map.json`, which says what every reference on the board is.

The importer never guesses. Chip resistors and capacitors follow a rule. Anything
else without a decision stops the import, and so does a board value that changed
after the decision was made. Reviewed records are never overwritten.

A part whose maker the board does not state is recorded as a generic, such as
`generic/battery_charger/sot-23-5/tp4054`.

### What was imported

| Board | References | With a part | Not a part | Undecided |
|---|---|---|---|---|
| Easyduino RP2040 | 65 | 47 | 18 | 0 |
| Watchy v3 | 84 | 71 | 9 | 4: C7, C9, L1, R12, marked "TBD" on the board |
| MPPT 2420 HC | 172 | 141 | 31 | 0 |

That is 109 distinct parts and 84 footprints. "Not a part" means test pads,
mounting holes and artwork.

### Problems found in the original boards

Taken from the boards' own files. Those marked * rest on reading a part number and
need a datasheet to confirm.

| Board | Problem |
|---|---|
| MPPT | C1, C2: the schematic says 390 µF, the parts list orders 560 µF |
| MPPT | C40: an 0805 capacitor is ordered for an 0603 footprint * |
| MPPT | C41: the ordered capacitor also looks like an 0805 on an 0603 footprint * |
| MPPT | RT1: a surface-mount thermistor is ordered for a through-hole footprint * |
| MPPT | D4: described as 40 V, but BAS70 parts are usually 70 V * |
| MPPT | U6: described as 128 Mbit, but the part number means 8 Mbit * |
| MPPT | P1: described as a 5-pin header, but it has 2 pins |
| RP2040 | R8, R10, R11 are on the board but missing from the parts list |
| Watchy | Several symbols belong to other parts, for example an MCP73831 symbol for the TP4054 charger. Their pin names need checking first |

## 9. Known limits

- **Nothing has been checked against a datasheet.** All records are `imported`, so
  none may be ordered yet.
- **Few limits are recorded.** They come only from the boards' own files, so most
  searches by need still return "might fit". Neither LDO has a current rating yet.

- Limits have no conditions yet, such as "at 85 °C". Add these when the first real
  datasheet needs them.
- One spelling per generic value (`5.1k`, not `5k1`) is a convention. The checker
  does not catch a second spelling.
- Reviewer names are text. Nothing proves who did the review.

## 10. AnchorSCAD models of parts

*Raised by Gianni and built 2026-12-26 (steps M.1 to M.4).* 39 of the 54 footprints that
have a KiCad 3D model on the three boards now have a shape. How to use it:
`wyred-parts/docs/database.md` and `wyred-3d/README.md`.

A part should be able to name an AnchorSCAD model, so a generated board shows a real
USB connector and not a plain box, and a case can use the connector's own anchors.

**Where the model is recorded.** On the **footprint** by default, because every 0402
resistor has the same body. A **part** can name its own when its body differs, such as
a tall and a short capacitor on the same pads.

| Field | Meaning |
|---|---|
| `shape` | The AnchorSCAD class, as `package.module:Class` |
| `args` | Its parameters, so one class covers a family of sizes |
| `evidence`, `review` | As for every other fact: where it came from, and whether it was checked |

A shape's own anchors are reached through the board, such as
`board.at("part", "J1", "opening")`. That replaced the `opening` field first proposed
here: the shape already names its anchors, so the database need not repeat them.

**How it is placed.** The shape's origin is the footprint's origin on the board
surface, with z pointing away from the board. One rule for every part, with no
per-part corrections.

**Which body is used**, best first:

1. the part's own model
2. its footprint's model
3. a box measured from KiCad's 3D model
4. a box of assumed height, coloured orange

**What must be checked.** The model is built and compared with the box measured from
KiCad's 3D model, where there is one. A difference above 0.1 mm on any face is an
error, which catches a model that is turned, off-centre or in the wrong units.

**Safety.** An AnchorSCAD model is Python code. Only classes from modules on an
approved list may be named, and the database checker reads the name without running it.

| Step | Goal | Repo | Est. LOC |
|---|---|---|---|
| M.1 | The fields above in the schemas, with bad examples that must be rejected | `wyred-parts` | 200 |
| M.2 | Export a file listing each component's model, using the board imports' reference-to-part map | `wyred-parts` | 200 |
| M.3 | Use that file when generating a board, with the size check | `wyred-3d` | 250 |
| M.4 | First models: parameterised chip resistor and capacitor, SOT-23, QFN, pin header, USB-C. This covers most of the RP2040 board | `wyred-parts` | 400 |

**Limits.** The sizes come from KiCad's 3D models, not datasheets, so a shape can only
be as right as KiCad's. One is known to be wrong: the RP2040 board's memory chip (U3)
is linked to a 1.6 x 2.1 mm model, too small to reach its own pads. It has no shape yet
and stays a box.

**Where the shapes live.** In `wyred-parts`, with the parts and the parts tool (decided
by Gianni, 2026-12-26). They are one module, `wyred_parts/shapes.py`. It alone needs
AnchorSCAD, so the database and its tools still run on plain Python.

**Level of detail.** A board passes its level down and each shape decides what to draw.
The size check runs at both `simple` and `full`. A fourth level, `exact`, skips the
database shapes and draws KiCad's own part models.
