"""KiCad's own part models, brought in as solids: the "exact" level of detail.

They come from the ``.glb`` that wyred-kicad exports beside the scene. Every colour
KiCad's model has is kept, so one solid can have several.
"""

from __future__ import annotations

import json
import math
import struct
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import anchorscad as ad
import numpy as np
import pythonopenscad as posc
from manifold3d import Manifold, ManifoldError
from manifold3d import Mesh as MeshData

WELD = 0.001        # mm; KiCad writes each face's corners separately
GREY = (0.5, 0.5, 0.5, 1.0)
WIDTHS = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}


class MeshError(ValueError):
    """A part model that is not a usable solid."""


def _local(node: Dict[str, Any]) -> np.ndarray:
    if "matrix" in node:
        return np.array(node["matrix"], float).reshape(4, 4).T
    x, y, z, w = node.get("rotation", (0, 0, 0, 1))
    out = np.eye(4)
    out[:3, :3] = np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ]) * np.array(node.get("scale", (1, 1, 1)))
    out[:3, 3] = node.get("translation", (0, 0, 0))
    return out


def _bodies(glb: Path) -> List[Tuple[str, List[Tuple[np.ndarray, np.ndarray, Any]]]]:
    """(reference, [(points in metres, triangles, colour)]) for each part model."""
    data = glb.read_bytes()
    size = struct.unpack("<I", data[12:16])[0]
    doc, base = json.loads(data[20:20 + size]), 28 + size

    def array(index: int, width: int) -> np.ndarray:
        a = doc["accessors"][index]
        view = doc["bufferViews"][a["bufferView"]]
        return np.frombuffer(data, WIDTHS[a["componentType"]], a["count"] * width,
                             base + view.get("byteOffset", 0) + a.get("byteOffset", 0)
                             ).reshape(-1, width)

    def colour(index: Any) -> Tuple[float, ...]:
        if index is None:
            return GREY
        found = doc["materials"][index].get("pbrMetallicRoughness", {}).get(
            "baseColorFactor", GREY)
        # glTF colours are linear light; screens and AnchorSCAD expect sRGB.
        return tuple(float(c) ** (1 / 2.2) for c in found[:3]) + (1.0,)

    out: List[Tuple[str, List[Any]]] = []

    def walk(index: int, place: np.ndarray, prims: Any) -> None:
        node = doc["nodes"][index]
        place = place @ _local(node)
        name = node.get("name", "")
        # The board's own layers have unnamed nodes, which KiCad writes as "=>...".
        if prims is None and name and not name.startswith("=>"):
            prims = []
            out.append((name, prims))
        if "mesh" in node and prims is not None:
            for prim in doc["meshes"][node["mesh"]]["primitives"]:
                points = array(prim["attributes"]["POSITION"], 3)
                prims.append((points @ place[:3, :3].T + place[:3, 3],
                              array(prim["indices"], 1).reshape(-1, 3).astype(np.int64),
                              colour(prim.get("material"))))
        for child in node.get("children", ()):
            walk(child, place, prims)

    for root in doc["scenes"][doc.get("scene", 0)]["nodes"]:
        walk(root, np.eye(4), None)
    return [(name, prims) for name, prims in out if prims]


def _pieces(corners: np.ndarray) -> np.ndarray:
    """A label for each triangle; triangles that touch share one."""
    label = np.arange(corners.max() + 1)
    while True:
        low = label[corners].min(axis=1)
        after = label.copy()
        for k in range(3):
            np.minimum.at(after, corners[:, k], low)
        after = after[after]
        if np.array_equal(after, label):
            return label[corners[:, 0]]
        label = after


class ColouredSolid(posc.Polyhedron):
    """A polyhedron whose triangles have their own colours in the viewer.

    Written out as OpenSCAD text it is an ordinary, uncoloured polyhedron.
    """

    paint: Any = None

    def renderObj(self, renderer: Any) -> Any:
        from pythonopenscad.m3dapi import RenderContextManifold
        return RenderContextManifold.with_manifold(renderer, self.paint)


class PartMesh:
    """One part's solids, in board coordinates."""

    def __init__(self, solids: List[Tuple[np.ndarray, np.ndarray, np.ndarray]]):
        self.solids = solids

    def bounds(self) -> List[float]:
        points = np.concatenate([p for p, _, _ in self.solids])
        return [*points.min(axis=0).tolist(), *points.max(axis=0).tolist()]


def _solids(name: str, prims: List[Any], move: Any) -> PartMesh:
    points = move(np.concatenate([p for p, _, _ in prims]) * 1000.0)
    start = np.cumsum([0] + [len(p) for p, _, _ in prims])
    corners = np.concatenate([t + s for (_, t, _), s in zip(prims, start)])
    paint = np.concatenate([np.tile(c, (len(t), 1)) for _, t, c in prims])
    _, first, same = np.unique(np.round(points / WELD).astype(np.int64), axis=0,
                               return_index=True, return_inverse=True)
    points, corners = points[first], same.reshape(-1)[corners]
    whole = (corners[:, 0] != corners[:, 1]) & (corners[:, 1] != corners[:, 2]) \
        & (corners[:, 0] != corners[:, 2])
    corners, paint = corners[whole], paint[whole]
    if not len(corners):
        raise MeshError("%s: the model is empty" % name)
    labels, out = _pieces(corners), []
    for piece in np.unique(labels):
        mine = labels == piece
        used, tris = np.unique(corners[mine], return_inverse=True)
        out.append((points[used], tris.reshape(-1, 3), paint[mine]))
    return PartMesh(out)


def _manifold(name: str, points: np.ndarray, tris: np.ndarray, paint: np.ndarray) -> Manifold:
    # Neighbours may differ in colour, so each triangle keeps its own three corners.
    # The merge lists say which corners are really one point.
    corners = tris.reshape(-1)
    order = np.argsort(corners, kind="stable")
    leader = np.empty(len(points), np.int64)
    leader[corners[order[::-1]]] = order[::-1]
    here = np.arange(len(corners))
    extra = here != leader[corners]
    a, b, c = (points[tris[:, k]] for k in range(3))
    normal = np.cross(b - a, c - a)
    normal /= np.maximum(np.linalg.norm(normal, axis=1), 1e-30)[:, None]
    data = MeshData(
        vert_properties=np.c_[points[corners], np.repeat(normal, 3, axis=0),
                              np.repeat(paint, 3, axis=0)].astype(np.float32),
        tri_verts=here.reshape(-1, 3).astype(np.uint32),
        merge_from_vert=here[extra].astype(np.uint32),
        merge_to_vert=leader[corners][extra].astype(np.uint32))
    try:
        solid = Manifold(data)
        if solid.is_empty():
            raise MeshError("%s: the model is empty" % name)
        return solid
    except ManifoldError as exc:
        raise MeshError("%s: KiCad's model is not a closed solid (%s)" % (name, exc))


def _facing_out(name: str, solid: Tuple[np.ndarray, ...]) -> Tuple[Manifold, np.ndarray]:
    points, tris, paint = solid
    made = _manifold(name, points, tris, paint)
    if made.volume() < 0:       # drawn inside out
        tris = tris[:, ::-1]
        made = _manifold(name, points, tris, paint)
    return made, tris


@ad.shape
@ad.datatree
class MeshBody(ad.Shape):
    """A part drawn from KiCad's own model. It is already in board coordinates."""

    name: str = ad.dtfield("", "Component name")
    mesh: object = ad.dtfield(None, "A PartMesh")

    def render(self, renderer):
        for piece in self.mesh.solids:
            solid, tris = _facing_out(self.name, piece)
            node = ColouredSolid(points=piece[0].astype(float), faces=tris)
            node.paint = solid
            renderer.add(node)
        return renderer

    @ad.anchor("The board's origin.")
    def base(self) -> ad.GMatrix:
        return ad.IDENTITY


def load_meshes(glb: Path, scene: Dict[str, Any], problems: Optional[List[str]] = None
                ) -> Dict[str, PartMesh]:
    """Component name -> KiCad's model of it. Components without a usable one are left out.

    ``problems`` gathers the reason for each model that is there but cannot be used.
    """
    ox, oy = scene["page_origin"]
    parts = [p for p in scene["components"] if p["ref"]]
    found: Dict[str, List[Any]] = {}
    for ref, prims in _bodies(glb):
        same = [p for p in parts if p["ref"] == ref]
        if not same:
            continue
        points = np.concatenate([p for p, _, _ in prims]) * 1000.0
        mid = (points.min(axis=0) + points.max(axis=0)) / 2
        where = (mid[0] - ox, -mid[2] - oy)
        part = min(same, key=lambda p: math.dist(p["at"], where))
        found.setdefault(part["id"], []).extend(prims)
    out = {}
    for part in scene["components"]:
        if part["id"] not in found:
            continue
        # KiCad seats parts on the copper; the scene seats them on the board's face.
        lift = (scene["thickness"] if part["side"] == "top" else 0.0) \
            - scene["seats"][part["side"]]

        def move(p: np.ndarray, lift: float = lift) -> np.ndarray:
            return np.c_[p[:, 0] - ox, -p[:, 2] - oy, p[:, 1] + lift]

        try:
            mesh = _solids(part["id"], found[part["id"]], move)
            for piece in mesh.solids:
                _facing_out(part["id"], piece)
            out[part["id"]] = mesh
        except MeshError as exc:
            if problems is not None:
                problems.append(str(exc))
    return out
