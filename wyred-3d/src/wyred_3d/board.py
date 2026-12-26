"""The AnchorSCAD model of a board, built from its ``*.scene.json``.

Anchors, for any component, hole or pad named in the scene:

  at("part", "U1")             where U1 sits, z pointing away from the board
  at("part", "U1", "top")      centre of the far side of U1's body
  at("part", "J1", "opening")  any anchor of J1's own shape, when it has one
  at("pad", "U1", "3")         pad 3 of U1, z pointing away from the board
  at("hole", "H1")             the hole's centre on the top face
  at("hole", "H1", "bottom")   the same hole on the bottom face
  at("edge", "J1")             where J1 meets or passes the board edge, z outward
  at("board", ...)             any anchor of the bare board

``detail`` sets how much is drawn, and is passed on to every part's shape, which decides
for itself what each level means:

  "box"      the board and a plain box for each part, the fastest
  "simple"   each part's shape without its small features; right for designing a case
  "full"     finer parts, and the board's drilled holes, pads, lettering, solder
             mask and tracks, with each layer and side separate
  "exact"    "full", with KiCad's own model of each part in place of the shape

Every level has the same anchors and the same overall sizes.

Bodies are plain boxes unless ``bodies`` supplies a better AnchorSCAD shape for a
component. Its origin goes where the component sits, z away from the board.
"""

from __future__ import annotations

import dataclasses
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import anchorscad as ad

from wyred_3d import copper
from wyred_3d.meshes import MeshBody, load_meshes

FORMAT = "wyred.board-scene/2"
ASSUMED_HEIGHT = 1.0    # mm, used and coloured differently when height is unknown

MEASURED_COLOUR = ad.Colour("#5b6470")
ASSUMED_COLOUR = ad.Colour("#e08a2c")
LAMINATE_COLOUR = ad.Colour("#c3b27a")  # bare board, seen at full detail
COPPER_COLOUR = ad.Colour("#c8743a")
PAD_COLOUR = ad.Colour("#d8b54a")
INNER_COLOURS = (ad.Colour("#4f8fd0"), ad.Colour("#b45fb8"), ad.Colour("#3fb3a8"),
                 ad.Colour("#d0607a"))

DETAILS = ("box", "simple", "full", "exact")


#: The usual meaning of the letters that start a part's name.
KINDS = {"R": "resistor", "C": "capacitor", "L": "inductor", "D": "diode", "LED": "LED",
         "Q": "transistor", "T": "transistor", "U": "chip", "Y": "crystal",
         "J": "connector", "P": "connector", "JP": "jumper", "SW": "switch",
         "SWD": "connector", "F": "fuse", "XF": "fuse holder", "H": "mounting hole",
         "MK": "mounting hole", "TP": "test point", "FID": "fiducial", "AE": "antenna",
         "M": "motor", "RT": "thermistor", "RV": "varistor"}


def describe(part: Dict[str, Any]) -> str:
    """What a part is, in a few words: "crystal Y1 12MHz".

    The kind comes first so that a list of parts keeps each kind together.
    """
    kind = KINDS.get(re.match(r"[A-Za-z]*", part["ref"])[0].upper(), "")
    if kind == "diode" and "LED" in part["footprint"].upper():
        kind = "LED"
    value = part["value"] if re.search(r"\w", part["value"]) else ""
    return " ".join(word for word in (kind, part["id"], value) if word)


# The board's own colours: KiCad's names for the usual ones. Green and white if unstated.
COLOURS = {"green": "#1f6b45", "red": "#a32020", "blue": "#1f4fa0", "purple": "#4b2a78",
           "black": "#1c1e20", "white": "#eeeeea", "yellow": "#c9a516"}


def shade(asked: Any, usual: str, lighter: float = 0) -> ad.Colour:
    """A KiCad colour name or "#rrggbb", made lighter by a fraction of the way to white."""
    named = COLOURS.get(str(asked or usual).lower(), str(asked))
    if not re.fullmatch("#[0-9a-fA-F]{6}([0-9a-fA-F]{2})?", named):
        named = COLOURS[usual]
    parts = [int(named[i:i + 2], 16) for i in (1, 3, 5)]
    return ad.Colour("#%02x%02x%02x" % tuple(round(p + (255 - p) * lighter) for p in parts))


def _under(name: str, depth: int) -> ad.Material:
    """A material that gives way to the parts, which are drawn first.

    AnchorSCAD cuts each material by all those before it, so the board and its copper,
    by far the most detailed, go last and are cut only once.
    """
    return ad.Material(name, priority=ad.Material("").priority - depth)


class NoSuchAnchor(LookupError):
    """A name that is not on this board."""


def load_scene(path: Path) -> Dict[str, Any]:
    scene = json.loads(Path(path).read_text(encoding="utf-8"))
    if scene.get("format") != FORMAT:
        raise ValueError("%s: expected format %s, found %s"
                         % (path, FORMAT, scene.get("format")))
    return scene


def _find(items: List[Dict[str, Any]], key: str, name: str, what: str) -> Dict[str, Any]:
    for item in items:
        if item[key] == name:
            return item
    raise NoSuchAnchor("no %s named %r; there are: %s"
                       % (what, name, ", ".join(str(i[key]) for i in items) or "none"))


def _polygon(points: List[List[float]], h: float) -> ad.LinearExtrude:
    path = ad.PathBuilder().move(points[0])
    for i, p in enumerate(points[1:], 1):
        path.line(p, ("side", i))
    path.line(points[0], ("side", len(points)))
    return ad.LinearExtrude(path.build(), h=h)


def _inside(x: float, y: float, loop: List[List[float]]) -> bool:
    hit = False
    for (ax, ay), (bx, by) in zip(loop, loop[1:] + loop[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            hit = not hit
    return hit


def at_detail(shape: ad.Shape, detail: str) -> ad.Shape:
    """The same shape at another level, when it has levels to choose from."""
    if getattr(shape, "detail", detail) == detail:
        return shape
    return dataclasses.replace(shape, detail=detail)


@ad.shape
@ad.datatree
class BoardModel(ad.CompositeShape):
    """A board with a body for each component and anchors for everything on it."""

    scene: dict = ad.dtfield(None, "The board geometry, from load_scene()")
    bodies: dict = ad.dtfield(None, "Better shapes by component name; the rest are boxes")
    detail: str = ad.dtfield("simple", "How much to draw: box, simple, full or exact")
    mesh_file: object = ad.dtfield(None, "KiCad's .glb, read only for exact detail")
    show_parts: bool = ad.dtfield(True, "Include component bodies, not just the board")

    # -- lookup ---------------------------------------------------------------
    def component(self, name: str) -> Dict[str, Any]:
        return _find(self.scene["components"], "id", name, "component")

    @staticmethod
    def has_body(part: Dict[str, Any]) -> bool:
        """Test points, fiducials and bare mounting holes have no body."""
        return bool(part["area"]) and (part["height"] is not None or len(part["pads"]) > 1)

    @staticmethod
    def height(part: Dict[str, Any]) -> float:
        return ASSUMED_HEIGHT if part["height"] is None else part["height"]

    def _face(self, side: str) -> float:
        return self.scene["thickness"] if side == "top" else 0.0

    def _outward(self, x: float, y: float, side: str, angle: float = 0) -> ad.GMatrix:
        frame = ad.translate((x, y, self._face(side))) * ad.rotZ(angle)
        return frame if side == "top" else frame * ad.rotX(180)

    # -- anchors --------------------------------------------------------------
    @ad.anchor("Where a component sits; 'top' is the far side of its body; or an anchor "
               "of its own shape.")
    def part(self, name: str, where: str = "seat", *args, **kwds) -> ad.GMatrix:
        part = self.component(name)
        frame = self._outward(*part["at"], part["side"], part["angle"])
        if where == "seat":
            return frame
        if where != "top" and name in (self.bodies or {}):
            try:
                return frame * self.bodies[name].at(where, *args, **kwds)
            except ad.IncorrectAnchorArgs as exc:
                raise NoSuchAnchor("component %s has no %r: %s" % (name, where, exc))
        if where != "top" or not self.has_body(part):
            raise NoSuchAnchor("component %s has no %r" % (name, where))
        (x0, y0), (x1, y1) = part["area"]
        flip = 1 if part["side"] == "top" else -1
        return frame * ad.translate(((x0 + x1) / 2, flip * (y0 + y1) / 2,
                                     self.height(part)))

    @ad.anchor("A component pad, on the side of the board the component is on.")
    def pad(self, name: str, pin: str) -> ad.GMatrix:
        part = self.component(name)
        pad = _find(part["pads"], "pin", str(pin), "pad of %s" % name)
        return self._outward(*pad["at"], part["side"], part["angle"])

    @ad.anchor("A mounting or locating hole, on the top or bottom face.")
    def hole(self, name: str, side: str = "top") -> ad.GMatrix:
        return self._outward(*_find(self.scene["holes"], "id", name, "hole")["at"], side)

    @ad.anchor("Where a component reaches past the board edge, z pointing outward.")
    def edge(self, name: str) -> ad.GMatrix:
        frame = self.edge_of(self.component(name))
        if frame is None:
            raise NoSuchAnchor("%s does not reach past the board edge; these do: %s"
                               % (name, ", ".join(self.edge_names()) or "none"))
        return frame

    def edge_of(self, part: Dict[str, Any]) -> Optional[ad.GMatrix]:
        if not self.has_body(part):
            return None
        (x0, y0), (x1, y1) = part["area"]
        cx, cy, h = (x0 + x1) / 2, (y0 + y1) / 2, self.height(part)
        base = ad.translate((*part["at"], self._face(part["side"])
                             + (h if part["side"] == "top" else -h) / 2)) \
            * ad.rotZ(part["angle"])
        outline = self.scene["outline"]
        found = []
        for turn, x, y, reach in ((0, x1, cy, x1 - cx), (90, cx, y1, y1 - cy),
                                  (180, x0, cy, cx - x0), (270, cx, y0, cy - y0)):
            frame = base * ad.translate((x, y, 0)) * ad.rotZ(turn) \
                * ad.rotY(90) * ad.rotZ(90)
            px, py, _ = frame.get_translation().A3
            if not _inside(px, py, outline):
                found.append((-reach, turn, frame))
        return min(found, key=lambda f: f[:2])[2] if found else None

    def edge_names(self) -> List[str]:
        return [p["id"] for p in self.scene["components"] if self.edge_of(p) is not None]

    # -- geometry ---------------------------------------------------------------
    def _drilled_board(self) -> ad.Maker:
        """The board with every hole, and its copper as thin raised sheets."""
        t, thin = self.scene["thickness"], copper.THICKNESS
        flat = copper.outline([self.scene["outline"]])
        for loop in self.scene["cutouts"]:
            flat -= copper.outline([loop])
        holes = copper.drills(self.scene)
        flat -= holes
        maker = copper.Sheet(flat, h=t).solid("board").material(_under("board", 2)) \
            .colour(LAMINATE_COLOUR).at()
        for n, layer in enumerate(self.scene["copper"]["inner"]):
            sheet = copper.inner(self.scene, layer) ^ flat
            if not sheet.is_empty():
                name = "tracks %d %s" % (n + 2, layer["name"])
                maker.add_at(copper.Sheet(sheet).solid(name).material(_under(name, 1))
                             .colour(INNER_COLOURS[n % len(INNER_COLOURS)]).at(),
                             post=ad.tranZ(layer["z"] - thin / 2))
        last = len(self.scene["copper"]["inner"]) + 2
        for side in ("top", "bottom"):
            pads = (copper.pads(self.scene, side) ^ flat)
            wires = (copper.wiring(self.scene, self.scene["copper"][side]) ^ flat) - pads
            words = copper.printing(self.scene, side) ^ flat
            coat = copper.coating(self.scene, side) ^ flat
            metal = wires + pads
            colours = self.scene["colours"]
            mask, print_ = colours["coating"][side], colours["printing"][side]
            plain, raised = shade(mask, "green"), shade(mask, "green", 0.25)
            ink = shade(print_, "white")
            cover = copper.COATING
            for name, sheet, colour, low, h in (
                    ("tracks", wires, COPPER_COLOUR, 0, thin),
                    ("pads", pads, PAD_COLOUR, 0, thin),
                    ("mask", coat - metal, plain, 0, cover),
                    ("mask", coat ^ metal, raised, thin, cover),
                    ("lettering", words - metal, ink, cover, copper.PRINT),
                    ("lettering", words ^ metal, ink, thin + cover, copper.PRINT)):
                if sheet.is_empty():
                    continue
                if name == "tracks":
                    name = "tracks %d" % (1 if side == "top" else last)
                name = "%s %s" % (name, side)
                maker.add_at(copper.Sheet(sheet, h=h).solid((name, low))
                             .material(_under(name, 1))
                             .colour(colour).at(), post=ad.tranZ(t + low if side == "top" else -low - h))
        return maker

    def _bare_board(self) -> ad.Maker:
        t = self.scene["thickness"]
        maker = _polygon(self.scene["outline"], t).solid("slab").at()
        for i, loop in enumerate(self.scene["cutouts"]):
            maker.add_at(_polygon(loop, t + 0.02).hole(("cutout", i)).at(),
                         post=ad.tranZ(-0.01))
        for hole in self.scene["holes"]:
            drill = ad.Cylinder(h=t + 0.02, r=hole["diameter"] / 2, fn=48)
            maker.add_at(drill.hole(("hole", hole["id"])).at("base"),
                         post=ad.translate((*hole["at"], -0.01)) * ad.rotX(180))
        return maker

    def build(self) -> ad.Maker:
        if self.scene is None:
            raise ValueError("BoardModel needs scene=load_scene(path)")
        unknown = set(self.bodies or ()) - {p["id"] for p in self.scene["components"]}
        if unknown:
            raise NoSuchAnchor("bodies given for parts not on this board: %s"
                               % ", ".join(sorted(unknown)))
        if self.detail not in DETAILS:
            raise ValueError("detail must be one of %s, not %r"
                             % (", ".join(DETAILS), self.detail))
        if self.detail in ("full", "exact"):
            maker = self._drilled_board()
        else:
            maker = self._bare_board().solid("board").material(_under("board", 2)) \
                .colour(shade(self.scene["colours"]["coating"]["top"], "green")).at()
        made: Dict[int, ad.Shape] = {}
        meshes = load_meshes(self.mesh_file, self.scene) \
            if self.detail == "exact" and self.mesh_file and self.show_parts else {}
        for part in self.scene["components"] if self.show_parts else ():
            better = (self.bodies or {}).get(part["id"])
            mesh = meshes.get(part["id"])
            if mesh is not None:
                maker.add_at(MeshBody(name=part["id"], mesh=mesh).solid("part_" + part["id"])
                             .material(ad.Material(describe(part))).at())
                continue
            if better is not None and self.detail == "box" and self.has_body(part):
                better = None
            if better is not None:
                if id(better) not in made:
                    made[id(better)] = at_detail(
                        better, "full" if self.detail == "exact" else self.detail)
                better = made[id(better)]
                maker.add_at(better.solid("part_" + part["id"])
                             .material(ad.Material(describe(part))).at(),
                             post=self.part(part["id"]))
                continue
            if not self.has_body(part):
                continue
            (x0, y0), (x1, y1) = part["area"]
            place = ad.translate((*part["at"], 0)) * ad.rotZ(part["angle"])
            top = part["side"] == "top"
            t = self.scene["thickness"]
            colour = ASSUMED_COLOUR if part["height"] is None else MEASURED_COLOUR
            for name, h, up in (("part_" + part["id"], self.height(part), top),
                                ("through_" + part["id"], part["through"], not top)):
                if h < 0.02 or x1 - x0 < 0.02 or y1 - y0 < 0.02:
                    continue
                box = ad.Box((x1 - x0, y1 - y0, h))
                maker.add_at(box.solid(name).material(ad.Material(describe(part))).colour(colour).at(),
                             post=place * ad.translate((x0, y0, t if up else -h)))
        return maker
