"""Run by KiCad's own Python: print where KiCad itself puts everything on a board."""

import json
import sys

import pcbnew

board = pcbnew.LoadBoard(sys.argv[1])
mm = pcbnew.ToMM
box = board.GetBoardEdgesBoundingBox()
print("POSITIONS " + json.dumps({
    "size": [mm(box.GetWidth()), mm(box.GetHeight())],
    "pads": [[f.GetReference(), p.GetNumber(), mm(p.GetPosition().x),
              -mm(p.GetPosition().y), "bottom" if f.IsFlipped() else "top"]
             for f in board.GetFootprints() for p in f.Pads()]}))
