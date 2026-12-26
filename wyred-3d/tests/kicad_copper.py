"""Copper as KiCad's own 3D export draws it, to compare with wyred_3d.copper."""

from __future__ import annotations

import json
import struct
from pathlib import Path

import numpy as np
from manifold3d import CrossSection


def faces(glb: Path, scene, side, kinds=("copper", "pad", "via")) -> CrossSection:
    """The copper surface at "top", "bottom" or a height, flattened, in scene coordinates."""
    data = glb.read_bytes()
    size = struct.unpack("<I", data[12:16])[0]
    doc, base = json.loads(data[20:20 + size]), 28 + size

    def array(index, width):
        a = doc["accessors"][index]
        v = doc["bufferViews"][a["bufferView"]]
        kind = {5123: np.uint16, 5125: np.uint32, 5126: np.float32}[a["componentType"]]
        return np.frombuffer(data, kind, a["count"] * width, base + v.get("byteOffset", 0)
                             + a.get("byteOffset", 0)).reshape(-1, width)

    ox, oy = scene["page_origin"]
    found = []
    for mesh in doc["meshes"]:
        if mesh.get("name", "").rsplit("_", 1)[-1] not in kinds:
            continue
        for prim in mesh["primitives"]:
            corners = array(prim["attributes"]["POSITION"], 3) * 1000.0
            tri = corners[array(prim["indices"], 1).reshape(-1, 3)]
            normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
            level = np.abs(normal[:, 1]) > 0.99 * np.linalg.norm(normal, axis=1)
            height = tri[:, :, 1].mean(1)
            # Inner layers are in the same mesh, well inside the board.
            if side == "top":
                here = height > scene["thickness"] - 0.15
            elif side == "bottom":
                here = height < 0.05
            else:       # KiCad leaves the outer copper out of the board's thickness
                here = np.abs(height - side) < 0.09
            flat = tri[level & here]
            x, y = flat[:, :, 0] - ox, -flat[:, :, 2] - oy
            area = (x[:, 1] - x[:, 0]) * (y[:, 2] - y[:, 0]) \
                - (x[:, 2] - x[:, 0]) * (y[:, 1] - y[:, 0])
            for px, py, a in zip(x, y, area):
                if abs(a) > 1e-7:
                    found.append(np.c_[px, py][:: 1 if a > 0 else -1])
    return CrossSection.non_zero(found)
