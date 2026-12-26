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
| KiCad warnings | 10 | 9 |
| Connected pins equal to the circuit | 126 of 126 | 154 of 154 |

Of the warnings, 7 on each board are the USB socket's lettering, which crosses the edge because the
socket does. Two are touching part outlines. The C5 has one more: two parallel tracks of the same
3.3 V signal merge with a 0.110 mm contact. Both are connected elsewhere, so nothing depends on it.

`run_radio_board_tests.py` builds and checks both, and is part of `run_gate.py`.

## 2. The swap test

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

- Radio range, and the USB tracks' 90 Ω. Nothing in wyred checks either.
- The regulator's stability and heat. Its layout follows TI's advice, but was not simulated.
- The coil's datasheet came from TI's forum, not from its maker.
- The 3.3 V supply enters the inner layer through one 0.3 mm via on the C5. That should carry the
  0.6 A, but several would be better, and there is no layout word to ask for them.
- No independent review (step 4.2).

## 5. Found outside the plan's scope, not changed

| # | Where | What | Effect | Suggested |
|---|---|---|---|---|
| 1 | `wyred-3d`, `wyred_3d` | Footprints of boards made from source are called `wyred:...`, which the 3D tool did not know, so every part was a plain 1 mm box | The model was useless for checking a case. The generation design said this stage needed no change; that was wrong | **Fixed afterwards.** All 30 parts of each ESP32 board have their shape, and 46 of 47 on the RP2040 |
| 2 | `wyred-parts` | No shape for the 0805 capacitor or the USB socket variant with solid shell joints | Four boxes per board, even after 1 | **Fixed afterwards.** Left: the RP2040's flash chip. KiCad's model of it is 1.6 x 2.05 mm, the part 2 x 3 mm, so our size check would refuse a correct shape |
| 3 | `wyred-kicad`, `scene.py` | Two 3D exports into one folder at the same time break each other, because KiCad uses a fixed temporary name | An error, or a damaged file | Export in a temporary folder |
| 4 | `wyred_layout`, part numbers | Numbers have gaps (C1 to C4, then C13) | Looks odd; not wrong | Number the parts per board |
| 5 | `wyred_layout`, lettering | No room for the numbers of 8 parts on the C5 and 2 on the S31 | Harder to inspect by hand | Smaller lettering, or a printed drawing |

None of these blocks the two circuit boards. 1 and 2 were fixed at the user's request on
26 December 2026. The gate now fails if a part of either board has no shape.
