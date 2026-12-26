# Contract proposal: lasting part names, release numbers and part fields

*Status: ACCEPTED by Gianni, 2026-12-26 (by voice). Covers R30 to R35 in
[WyredRequirements.md](./WyredRequirements.md). Built the same
day into the contract (v4), the engine (0.2.0) and the examples. What is left is listed in §9.
It went first because every later file refers to parts by name.*

## 1. The problem, measured

**Rule-made parts have no unique name.** A part written by the author has a role, such as
`mcu`. A part made by a rule records only what it is for. Several parts share the same record:

| Design | Parts | Different identities |
|---|---|---|
| Three-phase bridge | 47 | 41 |
| Watchy | 82 | 56 |
| MPPT | 169 | 127 |

For example, four Watchy capacitors are all "ESP32-S3 application circuit: VDD3P3 decoupling".

This has two effects:

1. **Placement cannot be written.** "This capacitor beside that pin" needs a name for
   *this capacitor*, and most of what a placer handles is parts like it.
2. **Numbers move.** Unless a part's number is written by hand, `resolve.py` gives it the
   next free one. A new resistor early in the design shifts every later one.

## 2. A part's identity is its path

*Rewritten 2026-12-26 after Gianni's suggestion: do it the way AnchorSCAD does, as a path
through the design.*

Each part is identified by **where it comes from**: the blocks it is inside, then the rule
that made it, then its name within that rule.

```text
core/chip                          a part the author placed, inside the block "core"
core/chip/decouple/IOVDD_10        made by the rule "decouple" on that part, for pin 10
core/chip/decouple/IOVDD_22
core/crystal/load/in
left/pullups/1                     one of several identical parts
```

- **The path is made for you.** Blocks already have nested names in the engine
  (`core.chip`). This adds the rule and the part within it.
- **Every rule has a name.** One that makes several parts names each by its purpose, such as
  the pin it serves. It counts 1, 2, 3 only when they are truly interchangeable.
- **Why purpose before counting:** with C1, C2, C3, removing the first makes the second
  become the first, and everything attached to it moves to the wrong part. With
  `IOVDD_10`, nothing else changes.
- **The path is the only identity.** Placement rules, the layout file, test results, the 3D
  model's anchors and the desktop tool all use it, never the printed number.
- **It does not depend on order.** Adding a resistor elsewhere never changes a path.
- **Swapping the processor** keeps every path outside `core`, so those parts keep their places.
- **It changes only if the source is renamed or moved.** One line,
  `renamed("led_a", "status_led")`, carries the old placement and numbers across. Without it,
  the old part counts as removed and the new one as added, and the build says so.

Problems are errors: `PART_NAME_MISSING` and `PART_NAME_CLASH`.

New field on each component: `"path"`. Always present, so this changes every saved
example. That is why it should be done once, now.

## 3. Printed numbers are only labels

C5 on the board or in the parts list is a label for people. Nothing inside wyred depends on it.

- **Numbers are stable by default.** `<design>.numbers.json` maps each path to its printed
  number, and is saved with the source. Building again gives the same numbers.
- A new part takes the next number not in the map. Nothing else moves. A removed part's number
  stays out of use, so there may be gaps.
- **Numbers change only when you ask,** with a renumber command, for example so that they run
  in order across the board. It rewrites the map and closes the gaps.
- **Only people-facing output reads the map:** the parts list, the board's lettering, the
  assembly files and the drawings. No rule, placement or check may use it.
- **Each release keeps its own table.** The release is printed on the board, so "C5 on
  release X" always leads to one path, even if C5 is another part in a later release.
- A number fixed in source still wins.

## 4. Releases

Every output file gains a `release` value: a fingerprint of the compiled design, the saved
layout, the part records and the locked tool versions. Two different boards can no longer
carry the same stamp. The existing `stamp` keeps its meaning.

The board prints a short form of it with the revision, and leaves space for a serial number.
Test results record both.

`<design>.lock.json` lists what the build depended on: tool versions, factory limits, and
a fingerprint of each part record used. A build with a different tool version stops and
says so, unless asked to update the lock.

The release number of the source itself is **not** included: a comment change should not
make a new board.

## 5. New fields for each part

| Field | Meaning | If absent |
|---|---|---|
| `fitted` | `true`, `false`, or a list of variants it is fitted in | Fitted |
| `part` | The parts-database record it uses | An error in a finished board (R27) |
| `external` | The connector leaves the case, so it needs protection (R38) | Not external |

And for each connection, when known: `max_v` and `max_a`, which ratings are checked
against. Unknown is reported as unknown, never as a pass.

In the parts database, not the contract: conditions on a limit (for example "at 25 C"),
power used, heat resistance, and the circuit model with its licence.

## 6. Problems found, in one format

Every tool reports problems the same way, so a person, an AI model and the desktop tool
can all use them:

```json
{"code": "LAYOUT_RULE_BROKEN", "level": "error", "message": "C5 is 4.1 mm from pin 2; limit 3.0",
 "parts": ["mcu/decouple/VDD3P3_2"], "rules": ["core.cap_vdd1"],
 "source": {"file": "rp2040_core.py", "line": 42}, "at": [12.0, 27.1], "side": "top",
 "measured": 4.1, "limit": 3.0}
```

`source` needs the engine to remember the file and line of each declaration. It does not
today.

## 7. Cost

- Contract version change, and all saved examples regenerated once.
- Engine: name every part a rule makes, look numbers up, remember source lines. About 500 lines.
- Every existing rule in `lib_watchy.py`, `lib_mppt.py` and `lib_parts.py` must name its parts.
- The number files for Watchy and MPPT start from today's numbers, so nothing on them moves.

## 8. To approve

- [x] The path as each part's identity, and errors when a name is missing (§2)
- [x] Printed numbers as labels, kept stable by a saved map (§3)
- [x] Release fingerprint and lock file (§4)
- [x] The new fields (§5)
- [x] One format for problems (§6)

## 9. What was built, and what is left

Checked on 2026-12-26: all 18 example circuits have exactly the same parts, numbers, values
and connections as before. Every saved example only gained the new fields. 14 new tests
cover names, numbers, renaming, renumbering, releases, locks and problem reports.

Two things differ from the text above:

- A **`footprint`** field was added beside `part`, for parts made of the board itself (test
  pads), which have no database record.
- A rule must name its parts. The engine's own parts (pull-ups, capacitors, gate drivers)
  are named by the engine.

Left to do:

| What | Where |
|---|---|
| Print the release on the board, with room for a serial number | layout step |
| Add KiCad, router and factory limits to the lock | when the layout step writes files |
| Fit or leave off parts by product version, and allowed substitutes | parts list and factory files |
| Check the ratings in `max_v` and `max_a` | before the MPPT board |
| Report problems in the shared format from the harness and the KiCad tools too | each tool |
| Give a new revision its parent's number map without copying the file | engine |
| Choose database parts for Watchy and MPPT (only the RP2040 board names its parts so far) | their rules |
