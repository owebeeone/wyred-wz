# New words and file formats for board generation (proposal)

*Status: DRAFT for Gianni's review, 2026-12-26. Step 0.3 of
[WyredBoardGenerationDesign.md](./WyredBoardGenerationDesign.md). Nothing here is in the
language or the contract. Accepted formats land in `wyred-contract` with a version change.*

## 1. New words in wyred source

They follow the existing pattern: declared in a class body, named by the attribute they
are assigned to, and repeated for each use of a module. Parts are named by role, never by
a designator such as "U2". A design that uses none of them builds exactly as it does today.

`near`, `keepout`, `edge`, `thermal` and `separation` already exist and keep their meaning.

### Board

| Word | Says | Example |
|---|---|---|
| `outline` | Shape and size, or a file | `outline(width=21, height=51, corner=1)` |
| `layers` | Copper layers, thickness, planes, colours | `layers(4, thickness=1.6, plane={"In1": "GND"}, mask="black")` |
| `mounting` | Holes and the space their screws need | `mounting("M2", at="corners", inset=(4, 2.3))` |
| `factory` | A named set of manufacturing limits | `factory("standard_4_layer")` |

### Placement

| Word | Says | Example |
|---|---|---|
| `side` | Top or bottom | `side(["left", "right"], "bottom")` |
| `parallel` | Two rows, a set distance apart | `parallel("left", "right", spacing=17.78)` |
| `column`, `row` | Aligned, in this order, with a pitch | `column("reset", "boot", pitch=(5, 6))` |
| `beside` | Directly next to, aligned | `beside("led_resistor", "led")` |
| `near_pin` | Close to one pin, not just the part | `near_pin("cap", "mcu.vdd1", max_mm=3)` |
| `room` | Space kept free for tracks | `room("mcu", mm=0.6)` |
| `clear` | No copper or parts here, on any layer. A part can bring its own | `clear("module.antenna", layers="all")` |
| `group` | Parts that move together | `group("mcu", "flash", "crystal")` |
| `at` | A fixed position. The override in R15 | `at("usb", x=10.5, y=47.6, angle=180, why="fits case")` |

`room` and `near_pin` come from the placement test: `near` measures between whole parts,
which cannot say *which* supply pin a capacitor serves.

### Routing

| Word | Says | Example |
|---|---|---|
| `width` | Track width, or the current it must carry | `width("VBUS", amps=1)` |
| `pair` | Two signals routed together | `pair("usb.dp", "usb.dm", impedance=90)` |
| `pour` | Copper area for a supply or ground | `pour("GND", layers=["top", "bottom"])` |

### Lettering

| Word | Says | Example |
|---|---|---|
| `label` | A text, and what it belongs to | `label("RST", beside="reset")` |
| `label_pins` | Names for pins, taken from the wiring | `label_pins(["left", "right"], side="bottom")` |

## 2. Hard and soft

- **Hard:** the build fails if broken. This is the default for everything with a number.
- **Soft:** affects the score only, written `prefer=True`.

Every rule is checked on the finished board by the independent checker, whether hard or
soft, and the result shows the measured value.

## 3. File formats

All three are JSON with sorted keys, like wyred's other outputs. Lengths are in mm. The
origin is the lower left of the outline, x to the right and y **up**, the same as the
board model we already have. Only `wyred-kicad` converts to KiCad's y-down form.

### `<name>.placement.json`: rules about position

The format in `WyredPlacementSemantics.md`, with the new kinds and two new fields:

```json
{"id": "core.cap_vdd1", "kind": "near_pin", "subjects": ["core.cap1", "core.mcu.1"],
 "params": {"max_mm": 3.0}, "strength": "hard",
 "from": {"level": "part", "source": "wyred-parts:RP2040"}}
```

`from` answers "why is this here?" (R12), and gives the order for combining rules.

### `<name>.board.json`: the board and its limits

```json
{"format": "wyred.board/1",
 "outline": {"points": [[0, 0], [21, 0], [21, 51], [0, 51]], "corner": 1.0},
 "layers": [{"name": "top", "copper_mm": 0.035}, {"name": "d1", "material": "FR4", "mm": 0.1}],
 "limits": {"clearance": 0.127, "track": 0.127, "hole": 0.2, "ring": 0.15},
 "classes": [{"name": "power", "nets": ["VBUS"], "width": 0.5, "clearance": 0.15}],
 "pairs": [{"nets": ["USB_DP", "USB_DM"], "width": 0.2, "gap": 0.15}]}
```

Naming each layer's material now is what lets heat analysis be added later (R17).

### `<name>.layout.json`: the generated result

```json
{"format": "wyred.layout/1",
 "inputs": {"netlist": "sha256:…", "placement": "sha256:…", "board": "sha256:…"},
 "made_by": {"placer": "wyred-layout 0.1", "seed": 5, "router": "…"},
 "parts": [{"role": "core.mcu", "at": [10.6, 21.3], "angle": 0, "side": "top",
            "because": ["core.cap_vdd1"], "fixed": false}],
 "tracks": [{"net": "USB_DP", "layer": "top", "width": 0.2, "points": [[1, 2], [1, 5]]}],
 "vias": [{"net": "GND", "at": [3, 4], "diameter": 0.6, "drill": 0.3}],
 "areas": [{"net": "GND", "layer": "In1", "points": [[0, 0], [21, 0], [21, 51]]}],
 "texts": [{"text": "GP0", "side": "bottom", "at": [2.1, 49.7], "size": 0.7,
            "because": ["pin_names"]}]}
```

This file is a record, not source. If its inputs have changed, it is a starting point for
the next build and never accepted as the answer.

## 4. Problems the build must report

| Code | Meaning |
|---|---|
| `LAYOUT_RULES_CONFLICT` | Two hard rules cannot both hold. Names both, and where each came from |
| `LAYOUT_DOES_NOT_FIT` | The parts cannot fit the outline |
| `LAYOUT_RULE_BROKEN` | A hard rule fails on the finished board |
| `LAYOUT_UNROUTED` | Connections left without a track. Lists them |
| `LAYOUT_STALE` | The saved layout does not match its inputs |
| `LAYOUT_LOOSENED` | A check was relaxed without a reason, may never be relaxed, or does not exist |
| `LAYOUT_SAVED` | The saved layout is damaged, or has other parts than the source |
| `LAYOUT_BUSY` | Another build is using the output folder |

Two optional additions to `board.json` (2026-12-26): a class may have
`"neck": {"width": 0.25, "length": 3}`, which allows thinner pieces of track up to that length,
and `"check_reasons": {"code": "why"}` explains entries of `checks`. In `layout.json`, a via with
`"fixed": true` was put there by the source, and routing keeps it.

Each needs a deliberately broken example that must fail on every run.

## 5. To settle in review

1. Is `at(...)` with a required reason the right escape hatch?
2. Are hard rules the right default?
3. Should `edge` keep compass names, or use "usb end" and "debug end"? Proposed: keep
   north, south, east and west, seen from the top.
4. `mounting` must decide what a screw head may overlap. On the Easyduino, screw heads
   overlap header pads. Proposed: report it, and let the board accept it with a reason.

## Findings from carrying three real boards (2026-12-26)

`wyred-kicad` now reads a KiCad board into these three files and writes it back. Easyduino,
Watchy and Libre Solar come back the same. The draft above was too small for that. It needs:

- **Paths:** arcs, cut-outs, and a width for the outline line.
- **Board:** 18 limits rather than 4, how serious each check is, mask and paste margins, via
  covering, finish, and the origins used by the factory files.
- **Areas:** several layers, a priority, how pads join, what happens to islands, and separate
  keep-out areas. **Two overlapping areas must not have the same priority:** KiCad then
  chooses by a random number.
- **Texts:** a layer instead of a side, alignment, and mirroring.
- **Parts:** the signal on every pin, a value, and whether the part is fitted.

Still not carried: dimension drawings, groups, and links to a KiCad schematic. KiCad has no
way to say "these two signals are a pair", so the reader guesses from names, wrongly for
crystals. Pairs must come from wyred source.

KiCad also fills copper slightly differently each time. The untouched Libre Solar board,
converted twice, differs from itself by 0.0025 mm2, so comparisons need a small allowance.
