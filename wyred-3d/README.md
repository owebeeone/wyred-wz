# wyred-3d — boards as AnchorSCAD models

Turns any KiCad board into an AnchorSCAD model with an anchor for every part, pad, hole
and edge connector, so a case or test fixture can attach to the real board. Models are
generated, never written by hand.

## Use

Set up once:

```bash
uv venv -p 3.13 .venv && uv pip install -p .venv/bin/python -e '../wyred-parts[shapes]' -e '.[viewer]'
```

That gets the published viewer. To use the newest local one instead, install it on top:

```bash
A=../../anchorscad-wz P=../../grip-pyrolyze-wz; uv pip install -p .venv/bin/python -e "$A/anchorscad[desktop]" -e $A/anchorscad-core -e $A/pythonopenscad -e $P/pyrolyze -e "$P/pyrolyze-qt6[desktop]" -e "$P/pyrolyze-gryth[qt6]"
```

Generate a model and open it in the AnchorSCAD viewer:

```bash
.venv/bin/python -m wyred_3d BOARD.kicad_pcb --out build/boards --open
```

Use it in a design:

```python
from easyduino_rp2040_board import EasyduinoRP2040Board

board = EasyduinoRP2040Board()
board.at("edge", "J1")       # the USB connector at the board edge, pointing outward
board.at("hole", "H1")       # a mounting hole
board.at("part", "U1", "top")  # the top of the 3.3 V regulator
board.at("part", "J1", "opening")  # the mouth of the USB socket
board.at("pad", "U1", "3")   # one of its pads
```

`show_parts=False` leaves only the bare board.

## Level of detail

`detail` is passed from the board down to every part, and each part's shape decides what
to draw. Anchors and overall sizes are the same at every level.

| `detail` | What is drawn | Use it for |
|---|---|---|
| `"box"` | The board and a plain box for each part | Quick fit checks |
| `"simple"` (default) | Each part's shape | Designing a case |
| `"full"` | Finer parts, drilled holes, pads, lettering, solder mask, and the tracks of each copper layer | Looking at the board |
| `"exact"` | `full`, with KiCad's own model of each part in place of its shape | The closest look at the real thing |

In the AnchorSCAD viewer, choose `default`, `exact`, `full` or `box` from the model list. At
`full` and `exact`, every copper layer has its own entry, so each can be hidden, inner ones included.
Hide `mask top` or `mask bottom` to see bare copper. The mask's openings are KiCad's own,
and its colour is the one the board states, or green.

`<name>.full.html` is a page with KiCad's own detailed part models. It opens in any
browser, offline, with buttons to hide parts, coating, lettering, board and each layer.

## Part shapes

The parts database (`wyred-parts`) names a shape for each footprint, and optionally for
a single part. The shapes live there too. Without `wyred-parts` installed, every body
is a box.

- Overall sizes match KiCad's 3D models; the details are simplified.
- Every shape is compared with KiCad's 3D model. If any face is more than 0.1 mm out,
  **the board is not generated** and the message names the part.
- `--boxes` ignores the database. `--map wyred-parts/imports/BOARD.map.json` also uses
  models recorded on single parts.
- Only shape modules that `wyred-parts` approves are ever imported, because naming a
  shape runs its code.

To add a shape, see `wyred-parts/docs/database.md`.

## Good to know

- `exact` needs the `.glb` that KiCad exports, and is only offered when there is one. A part
  KiCad has no model for keeps its database shape. Anchors such as a USB `opening` still
  come from the database shape.
- Tracks are drawn as KiCad saved them. Text drawn in copper is left out, custom-shaped
  pads are drawn as rectangles, and every via is taken to go right through.
- Lettering needs KiCad's 3D export, so it is missing from boards made without it.
- A part with no shape in the database is a **plain box**. Grey ones were measured from KiCad's 3D models. Orange
  ones have an **assumed height of 1 mm**, because the part has no 3D model. Do not
  design a tight lid over an orange part.
- A box covers a part's widest extent, so a part with pins through the board also gets
  a box on the other side.
- An edge anchor exists only where a part reaches past the board outline.
- wyred places parts in a row and draws no outline yet, so models of wyred's own
  boards have the right parts in placeholder positions.

## How it fits

`wyred_kicad.scene` reads the KiCad file and writes `<name>.scene.json`. This package
reads that file, and takes part shapes from `wyred-parts`. wyred's board generation writes one for every board it makes.

Tests: `.venv/bin/python tests/run_tests.py`
