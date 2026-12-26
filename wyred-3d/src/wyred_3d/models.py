"""Turn the parts database's model names into shapes, and check that they fit.

The database says which AnchorSCAD class draws a part. KiCad's own 3D model, where a
board has one, says how big that part is. A shape that disagrees is refused: it is
probably turned, off-centre or in the wrong units.
"""

from __future__ import annotations

import importlib
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

import anchorscad as ad
from anchorscad.renderer import render
from pythonopenscad.materials import export_regions

FORMAT = "wyred.part-models/1"
TOLERANCE = 0.1     # mm, on each of the six faces


class ModelError(ValueError):
    """A part model that cannot be used."""


def load_models(path: Path) -> Dict[str, Any]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("format") != FORMAT:
        raise ModelError("%s: expected format %s, found %s"
                         % (path, FORMAT, data.get("format")))
    return data


def choose(scene: Dict[str, Any], models: Dict[str, Any]) -> Dict[str, Any]:
    """Component name -> model. A part's own model wins over its footprint's."""
    chosen = {}
    for part in scene["components"]:
        model = models["components"].get(part["ref"]) \
            or models["footprints"].get(part["footprint"])
        if model:
            chosen[part["id"]] = model
    return chosen


def make_shape(model: Dict[str, Any]) -> ad.Shape:
    module, _, name = model["shape"].partition(":")
    # Naming a class runs its code, so the parts database decides which are allowed.
    from wyred_parts.layout import SHAPE_MODULES
    if module not in SHAPE_MODULES:
        raise ModelError("%s is not from an approved module (%s)"
                         % (model["shape"], ", ".join(SHAPE_MODULES)))
    cls = getattr(importlib.import_module(module), name, None)
    if not (isinstance(cls, type) and issubclass(cls, ad.Shape)):
        raise ModelError("%s is not an AnchorSCAD shape" % model["shape"])
    args = {k: tuple(v) if isinstance(v, list) else v for k, v in model["args"].items()}
    try:
        return cls(**args)
    except TypeError as exc:
        raise ModelError("%s does not accept %s: %s" % (model["shape"], args, exc))


def shapes(chosen: Dict[str, Any]) -> Dict[str, ad.Shape]:
    """One shared shape for each distinct model."""
    made: Dict[str, ad.Shape] = {}
    out = {}
    for name, model in chosen.items():
        key = json.dumps(model, sort_keys=True)
        if key not in made:
            made[key] = make_shape(model)
        out[name] = made[key]
    return out


def bounds(shape: ad.Shape) -> List[float]:
    """x0, y0, z0, x1, y1, z1 of the finished solid."""
    boxes = [solid.bounding_box()
             for _, _, solid in export_regions(render(shape).rendered_shape)]
    return [float(min(b[i] for b in boxes)) for i in range(3)] \
        + [float(max(b[i] for b in boxes)) for i in range(3, 6)]


def measured(part: Dict[str, Any]) -> List[float]:
    """KiCad's size for a component, in the same terms as :func:`bounds`."""
    (x0, y0), (x1, y1) = part["area"]
    if part["side"] == "bottom":
        y0, y1 = -y1, -y0
    return [x0, y0, -part["reach"], x1, y1, part["height"]]


def misfits(scene: Dict[str, Any], bodies: Dict[str, ad.Shape]
            ) -> Tuple[List[str], List[str]]:
    """(what is wrong, components whose size could not be checked)."""
    wrong, unchecked, sizes = [], [], {}
    faces = ("left", "front", "underside", "right", "back", "top")
    for part in scene["components"]:
        shape = bodies.get(part["id"])
        if shape is None:
            continue
        if part["height"] is None:
            unchecked.append(part["id"])
            continue
        if id(shape) not in sizes:
            sizes[id(shape)] = bounds(shape)
        off = ["%s %.2f, KiCad %.2f" % (face, mine, theirs) for face, mine, theirs
               in zip(faces, sizes[id(shape)], measured(part))
               if abs(mine - theirs) > TOLERANCE]
        if off:
            wrong.append("%s (%s, %s): %s" % (
                part["id"], part["footprint"], type(shape).__name__, "; ".join(off)))
    return wrong, unchecked
