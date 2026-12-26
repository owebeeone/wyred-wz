# Two Espressif RISC-V boards: ESP32-C5, then ESP32-S31

*Status: approved and carried out, 2026-12-26, except the review in step 4.2. The result is in
[WyredEspBoardsResult.md](./WyredEspBoardsResult.md). Replaces the ESP32-S3 in Phase 3 of
[WyredBoardGenerationDesign.md](./WyredBoardGenerationDesign.md).*

**Milestone:** two more boards from the tools that made the RP2040 board, sharing every block
except the processor. Every tool change that proves necessary is listed; the target is few.

## 1. What the documents say

| | ESP32-C5-WROOM-1 | ESP32-S31-WROOM-1 |
|---|---|---|
| Document | Datasheet v1.3 | **Pre-release v0.5**, 2026-09-18, marked preliminary |
| Module, on the board / antenna | 18 x 21 mm / 6.5 mm | 18 x 19.5 mm / 6 mm |
| Pads | 28 along two sides, and a ground pad in 9 pieces | 40 around three sides, 20 small ones underneath, and a ground pad in 9 pieces |
| GPIOs | 22, or 21 when the module has extra memory (PSRAM) | 54: **36 on the outer pads**, 18 underneath |
| Used by USB | GPIO13, GPIO14 | GPIO33, GPIO34. A second, fast USB is underneath |
| Boot button | GPIO28 to ground, GPIO27 left high | GPIO61 to ground, GPIO60 left high |
| Start-up pins to respect | GPIO2, 3, 7, 25, 26, 27, 28 | GPIO36, 37, 60, 61 |
| Supply must deliver | 0.6 A at 3.3 V | 0.6 A at 3.3 V |
| Highest listed radio current | 403 mA (5 GHz Wi-Fi) | 375 mA (2.4 GHz Wi-Fi) |
| Reset circuit | 10 kΩ and 1 µF on EN | the same |
| Supply capacitors | 22 µF and 0.1 µF | the same |

What follows from this:

- **The antenna hangs past the board edge.** Both design guides recommend it. `AtEdge` with an
  `overhang` can already say so. With no board under the antenna, no new word is needed to keep
  copper away. That word is only needed for a board that surrounds its antenna, so it is **not** a
  prerequisite here. Both guides also ask for 15 mm of free space around the antenna in the
  finished product, and plenty of ground vias near it.
- **Our regulator is too small.** It is counted as 200 mA. Espressif's S31 board uses a TI
  TLV62569 switching regulator with a 2.2 µH coil; its C5 board uses a similar SY8088.
- **The S31's outer pads are enough.** 36 GPIOs, less 2 for USB and GPIO36, leave 33. With 3.3 V,
  5 V, EN and four grounds that is exactly 40 pins. GPIO36 stays unconnected, because pulling it
  low at start-up selects 1.8 V for the flash. The small pads underneath stay unused.
- **No light or divider may sit on a start-up pin,** since it could change how the chip starts.

## 2. Scope

**May change:** `wyred-parts` (new parts), `wyred-examples` (circuits, boards, tests),
`wyred-3d/src/wyred_layout` (only what a step below proves necessary), `wyred-docs`, `dev-docs`.
**Reference only:** `wyred`, `wyred-contract`, `wyred-kicad`, `wyred-harness`, and everything
outside the workspace. A need found there is written down and brought to you first.

## 3. Proposed boards

| | C5 board | S31 board |
|---|---|---|
| Size without the antenna, to be confirmed by placing | about 25.4 x 48 mm | about 25.4 x 56 mm |
| Headers | 2 x 16, in the order of Espressif's C5-DevKitC-1 | 2 x 20 |
| Header rows apart | 22.86 mm: 1.1 mm between each header's pads and the module's | the same |
| Shared | USB-C, 3.3 V supply, reset and boot buttons, power light, one user light, test pads | the same |

Left out of both: a USB-to-serial chip and second USB socket (each chip has USB of its own), the
colour LED, Ethernet and the S31's fast USB.

**To compare with.** C5: the schematic of Espressif's own C5 board, same module. S31: only a
partial match, as its CoreBoard-1 uses the larger WROOM-3 module. We copy no layout.

## 4. Plan

### Phase 1 — Shared parts and blocks
*Milestone: the pieces both boards use, tested. The steps are independent.*

| Step | Goal | Where | Est. LOC |
|---|---|---|---|
| 1.1 | C5 module record: 29 pins, pads from Figure 11-1, start-up pins. A test compares every pin with the datasheet's table | `wyred-parts` | 300 |
| 1.2 | 3.3 V switching supply: regulator, coil, capacitors and feedback resistors, with their records and placement rules | `wyred-parts`, `wyred-examples` | 350 |
| 1.3 | Remaining parts: 1x16 header, 22 µF capacitor, USB surge protection | `wyred-parts` | 200 |
| 1.4 | A pin whose ground pad is in several pieces: try the existing words first, and change `PadVias` only if they fall short | `wyred-3d` | 150 |

### Phase 2 — The C5 board
*Milestone: a C5 board that passes every check, with a saved layout. Needs Phase 1.*

| Step | Goal | Where | Est. LOC |
|---|---|---|---|
| 2.1 | The core: module, reset circuit, boot pin, USB resistors; refuses a light on a start-up pin | `wyred-examples` | 300 |
| 2.2 | The board: shape, antenna past the edge, headers, rules, lettering | `wyred-examples` | 200 |
| 2.3 | Place, route, check; compare the circuit with Espressif's schematic; add to the gate | `wyred-examples` | 250 |

### Phase 3 — The S31 board
*Milestone: the swap test. 3.1 can run beside Phase 2; the rest follows it.*

| Step | Goal | Where | Est. LOC |
|---|---|---|---|
| 3.1 | S31 module record: 61 pins and the pads of Figure 11-1, marked preliminary, with the same test | `wyred-parts` | 350 |
| 3.2 | The core, offering what the C5 core offers | `wyred-examples` | 250 |
| 3.3 | The board, starting from the C5's source. Record each line that had to change and each tool change | `wyred-examples`, `dev-docs` | 200 |

### Phase 4 — Before ordering either board
*Milestone: a list of what is confirmed and what is not. Ordering is your decision.*

| Step | Goal | Where | Est. LOC |
|---|---|---|---|
| 4.1 | Check every pin and rating against the datasheets again. For the S31, compare with the newest version and list any difference | `dev-docs` | 100 |
| 4.2 | Review of both boards, in the way the build process was reviewed, if you ask for it | `dev-docs` | — |

## 5. Risks

- **The S31's documents may change.** Its record names the version, so a newer one can be compared.
- **USB tracks are not routed as a matched pair.** The guides ask for 90 Ω. At the 12 Mbit/s these
  ports use, short tracks usually work, but nothing here proves it.
- **A switching regulator is sensitive to layout.** Its rules must keep the coil and capacitors close.
- **Radio performance is not checked by anything in wyred.** It has to be measured on a real board.
- **Routing may fail at the first size tried.** Then the board grows or its rules change.

## 6. Decisions for you

1. **Antenna past the board edge?** Proposed: yes, as Espressif recommends. It sticks out about 6 mm
   and needs care in handling.
2. **C5 with PSRAM (N8R8)?** Proposed: yes, as on Espressif's board. It costs one GPIO.
3. **USB surge protection on both boards?** Proposed: yes, as on Espressif's boards.
4. **Three more datasheets** are needed for steps 1.2 and 1.3: TLV62569, a 2.2 µH coil, and the
   LESD5D5.0 surge diode.
