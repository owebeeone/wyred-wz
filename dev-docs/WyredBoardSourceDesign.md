# A board described entirely in wyred source

*Status: built for the Easyduino RP2040, 2026-12-26. It carries out Phase 1 of
[WyredBoardGenerationDesign.md](./WyredBoardGenerationDesign.md), and the placement part of
Phase 2.*

Status: **accepted at the frozen copy whose manifest has SHA-256
`b2b095470ff5776e0f4ccda01fecf9cab0283384ce38ecd2a0bb3ffc17ce6c99`, after
[WyredBoardSource-ReviewCode-3.md](./WyredBoardSource-ReviewCode-3.md) and
[WyredBoardSource-ReviewState-3.md](./WyredBoardSource-ReviewState-3.md) reported GO; this
accepts the process that makes the Easyduino RP2040 board from source only**. It does not
accept the board for ordering, and no other board has been through the process.

Changed since, and not reviewed: numbers in the source, and `PadVias` pads, are checked before
anything is placed (Code R3-P3-1 and R3-P3-2, State R3-P3-3). Still open, neither blocking: State
R3-P3-1 (a saved folder that cannot be written to is noticed only at the end) and R3-P3-2 (a
saved folder inside the build's own work folder is deleted).

## 1. What it does

One command turns wyred source into a finished KiCad board. No other board file is read.

| Comes from | What |
|---|---|
| `wyred-examples/easyduino_corpus/` | The circuit: parts, values, connections |
| `wyred-parts/db/` | Pads, holes and drawings of each part the circuit names |
| `wyred-examples/boards/easyduino_rp2040.py` | Outline, layers, placement rules, copper, lettering |
| `wyred-examples/boards/blocks.py` | Placement rules that come with a block, such as any RP2040 |
| `wyred-examples/boards/saved/` | The positions and tracks chosen for exactly that input. A record: it can be made again |

```text
circuit + parts ─┐
board source ────┼─> place ─> letter ─> three neutral files ─> KiCad board ─> route ─> check
                 │                              ^                                │
                 └── saved positions, tracks ───┴──── tracks and vias ───────────┘
```

The final board is always written from the three neutral files, after routing. KiCad
calculates the copper fill and does the checking.

## 2. Decisions

- **The outline is an AnchorSCAD path** with named sides. The same object is the board edge
  and can be extruded for a case. Parts at an edge are placed by the side's name. Arcs stay
  arcs; other curves become short lines, within 0.005 mm.
- **Parts are named by path**, `core/chip`, and pins as `core/chip.USB_DP` or `core/chip.10`.
  A `Near` rule between pins that share no signal is refused, which catches most mistakes. So
  is any word that names an unknown part, pin or side, and any two words that disagree.
- **Rules travel with blocks.** `rp2040_core("core")` brings 12 capacitor rules and those for
  the flash and crystal. A board adds only what is its own.
- **Copper:** each inner plane carries one supply and no tracks. Pours come from the outline.
- **Lettering comes from the wiring.** A header pin is called what the processor calls the
  pin it reaches. Text never covers a pad, hole, part or other text.
- **Fonts:** `"kicad"` is the default and stays editable text. `"hershey/<face>"` and a
  TrueType file are drawn as lines or shapes. A letter the font lacks is refused.
  A pin's name is always nearest its own pin.
- **The router is not believed.** KiCad checks each result, rejected tracks are removed and
  routed again, and loose ground copper is joined with vias. Several placements are tried.
- **Width is a rule.** Every piece of track has the width its signal asks for. Thinner pieces
  need a `neck` in the source, with a length, and are then listed.
- **`PadVias`** puts vias in a chip's ground pad before routing. They use the factory's smallest
  hole, 0.2 mm, and are covered underneath, so little solder can run away.
- **Checks for open connections, shorts and factory limits cannot be turned off.** Every other
  check that is off is listed on each build, with its count and reason.
- **The saved file is a record.** Fixed parts, placement rules and pad vias are held against the
  source again on every build. It is refused when the circuit, placement, copper, a footprint or
  the factory limits change (`LAYOUT_STALE`). Lettering and part values do not count.
- **A change starts from the saved positions.** `--update-saved` first moves only the parts that
  must move, then their neighbours, and everything only if that fails. Tracks are made anew.
- **One result or none.** A build works in a folder of its own and puts a complete, checked result
  in place. If it cannot finish, no earlier board or report is left to be mistaken for it.

## 3. Where the code is

`wyred_layout` is a package of its own inside the `wyred-3d` repository, because it needs
AnchorSCAD. It does not import `wyred_3d`, so it can move to its own repository later without
changes. The engine (`wyred`) and the contract are unchanged: the three files are still
drafts. All KiCad and router knowledge is in `wyred-kicad` (`route.py`).

## 4. Result for the Easyduino RP2040

| Measure | Result |
|---|---|
| KiCad's design rule check | 0 errors, 0 unconnected, 35 warnings |
| Track widths | All 25 pieces of the USB and system supply 0.5 mm, the other 486 0.2 mm. No necks |
| Vias in the chip's ground pad | 9 |
| Pin names nearest their own pin | 40 of 40 |
| Checks turned off by choice | 3, hiding 26 cases: small parts close together, and screw heads over the headers |
| Pins on the right signal | 224 of 224, read by KiCad and compared with the circuit |
| Placements that kept every rule | 7 of 20, with the saved seed. That one is routed again |
| Printed part numbers | 49 of 61. 12 have no room, and are listed by the build |

Of the 35 warnings, 28 are printing cut off at the board edge, by a pad opening or by other
printing. Six are slivers of the 3.3 V plane between two vias. One is a via joined to a
capacitor by a 0.2 mm track, where KiCad measures the joint as narrower.

Two pin names, GP15 and GP16, sit under a screw head once the board is screwed down.

The router drew tracks at the factory's minimum whenever it was stuck, because it reads that
limit from the KiCad project. It is now given the source's narrowest width instead.

Three rules made the difference between 4 to 9 loose connections and none: all test pads
underneath, a 1.1 V area on the supply layer, and more room round the chip. Hiding the outer
ground areas from the router also mattered: it had taken every ground pad inside them as
already connected.

**The real board's lettering is wrong at four pins.** The right header's pins 7, 9, 10 and 11
go to GPIO29, 28, 27 and 26 in the original's copper. It prints GP28, GP27, GP26 and RUN
there. Our names come from the wiring. Our circuit copies that wiring, so this board has no
reset pin on the header either.

## 5. Limits

- The outline can have any shape, but the placer treats the board as its bounding rectangle.
  On a board with a notch, KiCad's check would catch a part in it; the placer would not avoid it.
- Signals are routed one by one. Pairs with a set impedance are not supported.
- The factory limits have not been compared with a factory's current list.
- **No word yet keeps an area free of copper.** An ESP32-S3 module needs that under its antenna.
- No word yet puts a part at a chosen point away from an edge.
- Any change that affects copper routes the whole board again. Only positions are kept.
- Only one board has been through the process.
- Passing KiCad's checks does not show that the board works. The pin tables still need
  checking against datasheets.
- Routing succeeds for some placements, not all, so a new board may need rules adjusted.
- The USB pair is routed as two ordinary tracks. They are 20.1 and 19.2 mm long, 0.9 mm
  apart, and nothing enforces that.
- The tests use saved tracks and stand-ins for the router. The router itself is run only by
  `--update-saved`.
- The Hershey fonts package is MIT licensed. Whether the old letter shapes need a credit of
  their own has not been checked.
