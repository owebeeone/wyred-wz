# A board described entirely in wyred source

*Status: built for the Easyduino RP2040, 2026-12-26. It carries out Phase 1 of
[WyredBoardGenerationDesign.md](./WyredBoardGenerationDesign.md), and the placement part of
Phase 2.*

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
  A `Near` rule between pins that share no signal is refused, which catches most mistakes.
- **Rules travel with blocks.** `rp2040_core("core")` brings 12 capacitor rules and those for
  the flash and crystal. A board adds only what is its own.
- **Copper:** each inner plane carries one supply and no tracks. Pours come from the outline.
- **Lettering comes from the wiring.** A header pin is called what the processor calls the
  pin it reaches. Text never covers a pad, hole, part or other text.
- **Fonts:** `"kicad"` is the default and stays editable text. `"hershey/<face>"` and a
  TrueType file are drawn as lines or shapes. A letter the font lacks is refused.
- **The router is not believed.** KiCad checks each result, rejected tracks are removed and
  routed again, and loose ground copper is joined with vias. Several placements are tried.
- **Old tracks are refused** when the source, circuit, a footprint or the factory limits
  change (`LAYOUT_STALE`).

## 3. Where the code is

`wyred_layout` is a package of its own inside the `wyred-3d` repository, because it needs
AnchorSCAD. It does not import `wyred_3d`, so it can move to its own repository later without
changes. The engine (`wyred`) and the contract are unchanged: the three files are still
drafts. All KiCad and router knowledge is in `wyred-kicad` (`route.py`).

## 4. Result for the Easyduino RP2040

| Measure | Result |
|---|---|
| KiCad's design rule check | 0 errors, 0 unconnected, 29 warnings |
| Pins on the right signal | 224 of 224, read by KiCad and compared with the circuit |
| Placements that kept every rule | 7 of 20 |
| Of those, routed with no fault | 2 of 7. The better-placed one is saved |
| Printed part numbers | 49 of 61. 12 have no room, and are listed by the build |

Of the 29 warnings, 28 are printing cut off at the board edge, by a pad opening or by other
printing. One is a narrow neck in a ground area.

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
- Passing KiCad's checks does not show that the board works. The pin tables still need
  checking against datasheets.
- Routing succeeds for some placements, not all, so a new board may need rules adjusted.
- The USB pair is routed as two ordinary tracks. They are about 19 mm long and within 0.3 mm
  of each other, but nothing enforces that.
- `run_board_tests.py` uses saved tracks. The router itself is run only by `--update-saved`.
- The Hershey fonts package is MIT licensed. Whether the old letter shapes need a credit of
  their own has not been checked.
