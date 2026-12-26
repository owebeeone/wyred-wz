# AnchorSCAD findings from board models

Found on 2026-12-26 while viewing generated boards in the local viewer (`anchorscad`
commit `dcf7efb`). Nothing in the AnchorSCAD repositories was changed. None of these
blocks the board models.

## 1. The parts list cannot be grouped for a Python model

**Kind:** limitation, confirmed in the code.

- A model can give a shape both a `Part` ("R1 10K") and a `Material` ("resistor"). The
  viewer's Materials view already groups by material.
- `python_scene` in `anchorscad_desktop/scene.py` names each entry after its material
  only, because `export_regions` in PythonOpenSCAD passes on the material and drops the
  part. All fifteen resistors would read "resistor 1", "resistor 2" and so on.
- **Effect:** a board shows about 50 to 150 entries in one flat list. For now each part has
  its own material, named with the kind first ("resistor R1 10K"), so that kinds stay
  together.
- **Suggestion:** pass the part's name through as well, and use it as the entry's name.
  More than two levels (passive, then resistor, then R1) needs a tree of names, for
  example by splitting the material's name on "/".

## 2. The window stops responding while a large model loads

**Kind:** reported by Gianni; cause not established.

- The full RP2040 board showed a spinning cursor before it appeared.
- During a later reload the window's own process was at 98% CPU while the separate process
  that builds the model was idle, so the time goes on the window's side after the build.
- Models are built on a separate thread. Sending the finished meshes to the graphics card
  (`Renderer.set_scene`) and building the parts list are candidates, but neither was
  measured.

## 3. Each material is cut by every one before it

**Kind:** optimisation opportunity, measured.

- `anchorscad/renderer.py` subtracts all higher-priority materials from each material, so
  the work grows with the square of the number of materials.
- Giving the board and its copper the lowest priority cut the full RP2040 board's drawing
  time from 20 to 7 seconds.
- **Suggestion:** skip a subtraction when the two shapes' bounding boxes do not touch.

## 4. The newest viewer does not run with published PyRolyze

**Kind:** confirmed.

- It imports `pyrolyze_qt6.extensions.controls`, which is not in the published
  `pyrolyze-qt6` 0.1.7, though its `pyproject.toml` accepts that version.
- **Suggestion:** release `pyrolyze-qt6` first and raise the minimum version.
