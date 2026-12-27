# The ESP32-C5 and ESP32-S31 boards: result

*26 December 2026. Result of [WyredPlanEspBoards.md](./WyredPlanEspBoards.md), Phases 1 to 3 and
step 4.1. Not reviewed by anyone else, and neither board has been built. Do not order them yet.*

## 1. What there is now

| | ESP32-C5 | ESP32-S31 |
|---|---|---|
| Source | `wyred-examples/boards/esp32_c5.py` | `wyred-examples/boards/esp32_s31.py` |
| Size, and antenna past the edge | 25.4 x 48 mm, 6.5 mm | 25.4 x 56 mm, 6 mm |
| Headers | 2 x 16, in the order of Espressif's DevKitC-1 | 2 x 20, in the order of the module's edges |
| KiCad errors / unconnected pins | 0 / 0 | 0 / 0 |
| KiCad warnings | 11 | 14 |
| Connected pins equal to the circuit | 140 of 140 | 168 of 168 |

Of the warnings, 7 on each board are the USB socket's lettering, which crosses the edge because the
socket does. The others are part outlines that touch each other or a solder pad, and on the S31 one
narrow contact: a via that grazes the module's IO3 pad. A 0.2 mm track joins the two as well, so nothing
depends on it.

`run_radio_board_tests.py` builds and checks both, and is part of `run_gate.py`.

### Test pads for a factory jig (added 27 December 2026)

Each board has 18 bare pads on its back, 1.5 mm across, instead of the four of 0.5 mm. They are at
the same places on both, so one jig fits both. Positions are the pad's middle in mm, from the corner
at the left of the USB socket, seen from the top. Rows are 3.8 mm apart and columns 3.2 mm.

| y \ x | 7.9 | 11.1 | 14.3 | 17.5 |
|---|---|---|---|---|
| 29.2 | B (IO9 / IO7) | LED (IO10 / IO35) | | |
| 25.4 | TMS (IO2 / IO57) | TDI (IO3 / IO56) | TCK (IO4 / IO55) | TDO (IO5 / IO54) |
| 21.6 | EN | A (IO8 / IO6) | RX | TX |
| 17.8 | 3V3 | GND | GND | BOOT (IO28 / IO61) |
| 14.0 | 5V (after the diode) | D- | D+ | VBUS |

In brackets: the pin of the C5 / of the S31. A and B are ordinary pins: a test program drives one
and reads the other. Do not connect a cable to the socket while the jig uses D- and D+.

The chips take JTAG from USB unless a setting burnt into the chip says otherwise (C5 datasheet
table 4-7, S31 the same), so the jig can load and debug by USB alone. The four JTAG pads are for a
separate probe, and normally need that setting.

**Two registration holes** take the jig's 2.0 mm dowel pins: 2.1 mm, bare, at (5.2, 2.2) and (20.2, 2.2)
on both boards, with no copper within 0.45 mm. They went in without moving any other part. The jig is
designed in [WyredTestJigDesign.md](./WyredTestJigDesign.md).

`run_radio_board_tests.py` checks the holes, what each pad joins, its size, the distance to its neighbours, and
that both boards have the same places.

## 2. The swap test

*The line counts are of 26 December. The test pads added 13 lines to these files.*

**Going from the C5 to the S31 took 91 lines in three new files, and no change to any tool.**

| File | Lines | Holds |
|---|---|---|
| `easyduino_corpus/lib_esp32s31.py` | 37 | Which pin does what |
| `easyduino_corpus/esp32_s31_board.py` | 34 | The longer headers |
| `boards/esp32_s31.py` | 20 | Size, antenna, name, USB pins |

The S31's module record and footprint in `wyred-parts` come on top. `RadioBoard`, the circuit and
the board alike, never names a module's pin.

Two changes to shared files were made while doing the S31, and both improve the C5 as well:

- The printed name was shortened from "wyred ESP32-..." because the longer one did not fit the S31.
- The reset filter now has to stand right below the module. It had been placed up to 35 mm from the
  pin. Espressif asks for this wire to be as short as possible.

The C5 needed one tool change: `wyred_layout` stopped with an error on a header pin that joins
nothing. It now prints "NC", and there is a test for it.

The S31 was harder to route. None of the first 8 placements passed, because the USB supply track
came out too thin. With `--tries 20` it passed.

## 3. Checked again against the documents (step 4.1)

| What | Result |
|---|---|
| Module pins, by script against the datasheet tables | C5 29 of 29, S31 61 of 61 |
| Reset 10 kΩ and 1 µF, 22 µF and 0.1 µF at the module | As the datasheets ask |
| Boot button | On IO28 (C5) and IO61 (S31). The second pin, IO27 or IO60, is pulled high inside the chip |
| Start-up pins | Only headers join them, apart from the boot button and its resistor. The engine refuses a light there |
| 3.3 V supply | 3.31 V. The regulator gives 2 A and the coil 1.9 A; the modules ask for 0.6 A |
| C5 header order | Equal to the DevKitC-1 schematic V1.2, except the pins left open below |

**Left open on the C5 header:** IO15, which the version with PSRAM cannot use, and IO13 and IO14, which carry
USB. On the S31, IO33 and IO34 (USB) and IO36 have no header pin.

**S31 documents are preliminary** (module v0.5, chip v0.6). Compare them again before ordering.

## 4. Not proven

- Radio range, and the USB tracks' 90 Ω. The jig pads add a branch to both USB lines. Nothing in wyred checks either.
- The regulator's stability and heat. Its layout follows TI's advice, but was not simulated.
- The coil's datasheet came from TI's forum, not from its maker.
- The 3.3 V supply enters the inner layer through one 0.3 mm via on the C5. That should carry the
  0.6 A, but several would be better, and there is no layout word to ask for them.
- No independent review (step 4.2).

## 5. Found outside the plan's scope, not changed

| # | Where | What | Effect | Suggested |
|---|---|---|---|---|
| 1 | `wyred-3d`, `wyred_3d` | Footprints of boards made from source are called `wyred:...`, which the 3D tool did not know, so every part was a plain 1 mm box | The model was useless for checking a case. The generation design said this stage needed no change; that was wrong | **Fixed afterwards.** All 30 parts of each ESP32 board have their shape, and all 47 of the RP2040 |
| 2 | `wyred-parts` | No shape for the 0805 capacitor or the USB socket variant with solid shell joints | Four boxes per board, even after 1 | **Fixed afterwards.** So is the RP2040's flash chip: its board file shows a Texas Instruments chip of 1.6 x 2.1 mm, so the database now states that wrong size and overrules it |
| 3 | `wyred-kicad`, `scene.py` | Two 3D exports into one folder at the same time break each other, because KiCad uses a fixed temporary name | An error, or a damaged file | Export in a temporary folder |
| 4 | `wyred_layout`, part numbers | Numbers have gaps (C1 to C4, then C13). The test pads no longer do | Looks odd; not wrong | Number the parts per board |
| 5 | `wyred_layout`, lettering | No room for the numbers of 11 parts on the C5 and 4 on the S31 | Harder to inspect by hand | Smaller lettering, or a printed drawing |

None of these blocks the two circuit boards. 1 and 2 were fixed at the user's request on
26 December 2026. The gate now fails if a part of either board has no shape.
