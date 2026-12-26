#!/usr/bin/env python3
"""wyred_3d acceptance. Run with a Python that has wyred-3d installed:

    .venv/bin/python tests/run_tests.py

Part 1 uses a small made-up board. Part 2 checks the three reference boards
against KiCad's own engine, and is skipped loudly when either is absent.
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import anchorscad as ad
import numpy as np
from anchorscad.renderer import render

HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "src"))

import kicad_copper  # noqa: E402
from wyred_3d import BoardModel, NoSuchAnchor, load_scene  # noqa: E402
from wyred_3d import copper  # noqa: E402
from wyred_3d import generate as gen  # noqa: E402
from wyred_3d import meshes  # noqa: E402
from wyred_3d import models as md  # noqa: E402
from wyred_3d.board import DETAILS, describe, shade  # noqa: E402
from wyred_parts import shapes as parts  # noqa: E402

KICAD_PYTHON = Path(os.environ.get("WYRED_KICAD_PYTHON") or
                    "/Applications/KiCad/KiCad.app/Contents/Frameworks/"
                    "Python.framework/Versions/Current/bin/python3")
THIRD_PARTY = Path(os.environ.get("WYRED_THIRD_PARTY") or WORKSPACE / "third-party")
BOARDS = (("easyduino/Raspberry Pi Pico 2040/Easyduino_RP2040.kicad_pcb", {"J1"}, 46),
          ("watchy/Watchy.kicad_pcb", {"J2", "SW1", "SW2", "SW3", "SW4"}, 59),
          ("libre-solar-mppt-2420-hc/kicad/mppt-2420-hc.kicad_pcb", {"J4", "J5"}, 113))
TOLERANCE = 0.002   # mm; the scene file rounds to 0.0001
FAILED = []


def ok(cond: bool, what: str) -> None:
    print("%s %s" % ("ok  " if cond else "FAIL", what), flush=True)
    if not cond:
        FAILED.append(what)


def origin(frame):
    return [float(v) for v in frame.A[:3, 3]]


def outward(frame):
    return [float(v) for v in frame.A[:3, 2]]


def near(a, b, tol=TOLERANCE):
    return all(abs(x - y) <= tol for x, y in zip(a, b))


def missing(call, what):
    try:
        call()
        ok(False, what)
    except NoSuchAnchor:
        ok(True, what)


def part(name, at, side="top", angle=0, area=((-1, -2), (3, 2)), height=2.0, **more):
    return dict({"id": name, "ref": name, "value": "", "footprint": "L:F", "side": side,
                 "at": list(at), "angle": angle, "area": [list(p) for p in area],
                 "size_source": "3d model", "height": height, "through": 0.0, "reach": 0.0,
                 "pads": [{"pin": "1", "net": "A", "at": [at[0] + 1, at[1]],
                           "size": [1, 1], "drill": None, "plated": True,
                           "copper": [side], "radius": 0.0, "angle": angle}]}, **more)


def made_up():
    return {"format": "wyred.board-scene/2", "name": "t-1", "units": "mm",
            "source": {"file": "t.kicad_pcb", "sha256": ""}, "thickness": 1.5,
            "outline": [[0, 0], [40, 0], [40, 20], [0, 20]], "outline_source": "board",
            "cutouts": [[[30, 8], [32, 8], [32, 10], [30, 10]]], "page_origin": [0, 0],
            "holes": [{"id": "H1", "component": "H1", "at": [5, 15], "diameter": 3}],
            "components": [part("U1", (10, 10), angle=90),
                           part("U2", (20, 10), side="bottom"),
                           part("J1", (38.5, 5), area=((-3, -2), (3, 2)), height=4.0)],
            "models_not_found": [], "notes": [],
            "copper": {"top": {"tracks": [[10, 10, 20, 10, 0.5]], "areas": []},
                       "bottom": {"tracks": [], "areas": []}, "vias": [],
                       "inner": []},
            "printing": {"top": [], "bottom": []},
            "coating": {"top": [], "bottom": []},
            "colours": {"coating": {"top": None, "bottom": None},
                        "printing": {"top": None, "bottom": None}}}


def small_board() -> None:
    b = BoardModel(scene=made_up())
    ok(near(origin(b.at("part", "U1")), [10, 10, 1.5]), "a part's seat is on the top face")
    # Turned 90 degrees, the body's own centre (1, 0) lies at (0, 1) from the part.
    ok(near(origin(b.at("part", "U1", "top")), [10, 11, 3.5]), "the top of a turned part")
    ok(near(origin(b.at("part", "U2", "top")), [21, 10, -2]), "the top of a bottom-side part")
    ok(near(outward(b.at("part", "U2")), [0, 0, -1]), "a bottom part faces down")
    ok(near(origin(b.at("pad", "U1", "1")), [11, 10, 1.5]), "pad anchor")
    ok(near(origin(b.at("hole", "H1")), [5, 15, 1.5]), "hole anchor")
    ok(near(origin(b.at("edge", "J1")), [41.5, 5, 3.5]), "edge anchor is on the outer face")
    ok(near(outward(b.at("edge", "J1")), [1, 0, 0]), "edge anchor points off the board")
    ok(b.edge_names() == ["J1"], "only parts past the edge get an edge anchor")
    missing(lambda: b.at("part", "U9"), "unknown part refused")
    missing(lambda: b.at("edge", "U1"), "edge of an inner part refused")
    missing(lambda: b.at("pad", "U1", "7"), "unknown pad refused")
    missing(lambda: BoardModel(scene=made_up(), bodies={"U9": ad.Box((1, 1, 1))}),
            "a body for a part that is not there is refused")

    def volume(model):
        return solid(model).volume()

    bare = BoardModel(scene=made_up(), show_parts=False)
    want = (40 * 20 - 2 * 2 - math.pi * 1.5 ** 2) * 1.5
    ok(abs(volume(bare) - want) < 0.1, "bare board volume, with its hole and cutout")
    custom = BoardModel(scene=made_up(), bodies={"U1": ad.Cylinder(h=5, r=1)})
    ok(volume(custom) != volume(b), "a supplied body replaces the box")

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "t-1.scene.json"
        path.write_text(json.dumps(made_up()))
        ok(gen.generate(path, Path(tmp) / "o").name == "t_1_board.py", "module generated")
        path = Path(tmp) / "o" / "t-1.scene.json"
        path.write_text(path.read_text() + " ")
        done = subprocess.run([sys.executable, "-W", "ignore", str(path.with_name(
            "t_1_board.py"))], capture_output=True, text=True)
        ok(done.returncode != 0 and "has changed" in done.stderr, "a stale model refuses to load")
        path.write_text(json.dumps(dict(made_up(), format="other/9")))
        try:
            load_scene(path)
            ok(False, "another file format refused")
        except ValueError:
            ok(True, "another file format refused")


def refused(call, words, what):
    try:
        call()
        ok(False, what)
    except md.ModelError as exc:
        ok(words in str(exc), "%s (%s)" % (what, str(exc)[:70]))


def part_shapes() -> None:
    chip = {"shape": "wyred_parts.shapes:Chip", "args": {"length": 4, "width": 4, "height": 2}}
    scene = made_up()
    scene["components"] = [part("U1", (10, 10), area=((-2, -2), (2, 2)))]
    models = {"format": md.FORMAT, "footprints": {"L:F": chip}, "components": {}}
    fits = md.shapes(md.choose(scene, models))
    ok(md.misfits(scene, fits) == ([], []), "a shape of the right size is accepted")
    own = dict(models, components={"U1": dict(chip, args={"length": 4.5, "width": 4,
                                                         "height": 2})})
    bodies = md.shapes(md.choose(scene, own))
    ok(bodies["U1"].length == 4.5, "a part's own model wins over its footprint's")
    ok(len(md.misfits(scene, bodies)[0]) == 1, "a shape 0.25 mm too long is caught")
    scene["components"][0]["height"] = None
    ok(md.misfits(scene, bodies) == ([], ["U1"]), "an unmeasured part is listed, not passed")
    usb = made_up()
    usb["components"] = [part("J1", (10, 10)), part("J2", (20, 10), side="bottom")]
    board = BoardModel(scene=usb, bodies={n: parts.UsbCReceptacle() for n in ("J1", "J2")})
    for name, sign in (("J1", 1), ("J2", -1)):
        mouth = board.at("part", name, "opening").A
        ok(abs(abs(mouth[1][2]) - 1) < 1e-9 and abs(mouth[2][3] - (
            (usb["thickness"] if sign > 0 else 0) + sign * 3.31 / 2)) < 1e-6,
           "%s: the shape's own opening is an anchor on the board" % name)
    try:
        board.at("part", "J1", "nowhere")
        ok(False, "an anchor the shape lacks is refused")
    except NoSuchAnchor:
        ok(True, "an anchor the shape lacks is refused")
    seen = []
    inner = parts.Chip.build
    parts.Chip.build = lambda self: (seen.append(self.detail), inner(self))[1]
    try:
        for detail in DETAILS:
            seen.append(None)
            BoardModel(scene=made_up(), bodies={"U1": parts.Chip()}, detail=detail)
    finally:
        parts.Chip.build = inner
    told: list = []
    for level in seen:
        if level is None:
            told.append(set())
        else:
            told[-1].add(level)
    ok(all("full" in told[DETAILS.index(d)] for d in ("full", "exact"))
       and not any("full" in told[DETAILS.index(d)] for d in ("box", "simple")),
       "the board passes its detail level to a part, and exact asks shapes for full")
    # A cube whose top is red, once as drawn and once inside out.
    cube = np.array([[x, y, z] for x in (0, 1) for y in (0, 1) for z in (0, 1)], float)
    tris = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1],
                     [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])
    paint = np.tile([0.0, 0.0, 1.0, 1.0], (12, 1))
    paint[10:] = [1.0, 0.0, 0.0, 1.0]
    for order, what in ((tris, "a mesh"), (tris[:, ::-1], "an inside-out mesh")):
        body = meshes.MeshBody(name="X", mesh=meshes.PartMesh([(cube, order, paint)]))
        solid = [s for _, _, s in md.export_regions(md.render(body).rendered_shape)]
        reds = {tuple(v[:3]) for s in solid for v in s.to_mesh().vert_properties
                if v[6] > 0.99}
        ok(abs(sum(s.volume() for s in solid) - 1) < 1e-6
           and {r[2] for r in reds} == {1.0}, what + " is a solid with its own colours")
    try:
        md.render(meshes.MeshBody(name="X", mesh=meshes.PartMesh([(cube, tris[:-1], paint[:-1])])))
        ok(False, "a mesh with a hole in it is refused")
    except meshes.MeshError:
        ok(True, "a mesh with a hole in it is refused")
    try:
        BoardModel(scene=made_up(), detail="fine")
        ok(False, "an unknown detail level is refused")
    except ValueError:
        ok(True, "an unknown detail level is refused")
    ok(describe({"id": "Y1", "ref": "Y1", "value": "12MHz", "footprint": "a:b"})
       == "crystal Y1 12MHz" and describe({"id": "TP3", "ref": "TP3", "value": "~",
                                           "footprint": "a:b"}) == "test point TP3"
       and describe({"id": "D2", "ref": "D2", "value": "", "footprint": "LED_SMD:LED_0402"})
       == "LED D2", "a part is named by what it is")
    looks = [shade(c, "green").value for c in ("Black", None, "#102030", "FR4 natural")]
    ok(looks[0] != looks[1] and looks[1] == looks[3] and looks[2] != looks[1],
       "the board's own colour is used, and an unknown one falls back to green")
    looks = {kind: {str(b[1]) for b in getattr(parts, "Chip" + kind)().middle(1, 1, 0, 1)}
             for kind in ("Resistor", "Capacitor", "Inductor", "Fuse", "Led")}
    ok(len({frozenset(v) for v in looks.values()}) == 5, "each kind of chip looks different")
    header = parts.PinHeader(pins=3)
    ok(header.at("tip", 3).A[1][3] == -5.08, "a header pin's tip is an anchor")
    under = part("J1", (10, 10), side="bottom", area=((-1.27, -1.27), (1.27, 6.35)),
                 height=8.54, reach=3.0)
    scene["components"] = [under]
    ok(md.misfits(scene, {"J1": header}) == ([], []), "a shape under the board fits")
    refused(lambda: md.make_shape({"shape": "os:PathLike", "args": {}}), "approved",
            "an unapproved module is never imported")
    refused(lambda: md.make_shape({"shape": "wyred_parts.shapes:Nope", "args": {}}),
            "not an AnchorSCAD shape", "an unknown shape is refused")
    refused(lambda: md.make_shape({"shape": "wyred_parts.shapes:Chip", "args": {"lenth": 1}}),
            "does not accept", "a misspelt size is refused")
    with tempfile.TemporaryDirectory() as tmp:
        scene = made_up()
        path = Path(tmp) / "t-1.scene.json"
        path.write_text(json.dumps(scene))
        refused(lambda: gen.generate(path, Path(tmp) / "o", models), "do not fit",
                "a board with a wrong shape is not generated")


def pads_missed(scene, bodies):
    """Surface pads that nothing on the part's shape touches."""
    from manifold3d import Manifold
    solids, missed = {}, []
    for p in scene["components"]:
        shape = bodies.get(p["id"])
        if shape is None:
            continue
        if id(shape) not in solids:
            solids[id(shape)] = solid(shape)
        for q in p["pads"]:
            if q["drill"] or not q["pin"]:
                continue
            a = math.radians(-p["angle"])
            dx, dy = (q["at"][i] - p["at"][i] for i in (0, 1))
            x = dx * math.cos(a) - dy * math.sin(a)
            y = dx * math.sin(a) + dy * math.cos(a)
            y = y if p["side"] == "top" else -y
            probe = Manifold.cube((*[0.9 * v for v in q["size"]], 0.1), True) \
                .translate((x, y, 0.05))
            if (solids[id(shape)] ^ probe).volume() < 1e-6:
                missed.append("%s.%s" % (p["id"], q["pin"]))
    return missed


def solid(model):
    from pythonopenscad.materials import export_regions
    regions = [r[2] for r in export_regions(render(model).rendered_shape)]
    total = regions[0]
    for region in regions[1:]:
        total = total + region
    return total


def kicad_says(pcb: Path):
    out = subprocess.run([str(KICAD_PYTHON), str(HERE / "kicad_positions.py"), str(pcb)],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out.split("POSITIONS ", 1)[1])


def wrong_pads(model: BoardModel, truth) -> int:
    """How many of KiCad's pads have no anchor-side counterpart where KiCad has it."""
    ox, oy = model.scene["page_origin"]
    mine = {}
    for p in model.scene["components"]:
        z = model.scene["thickness"] if p["side"] == "top" else 0.0
        for q in p["pads"]:
            frame = model._outward(*q["at"], p["side"], p["angle"])
            assert abs(origin(frame)[2] - z) < 1e-9
            pin = q["pin"] if q["plated"] else ""   # KiCad drops these numbers
            mine.setdefault((p["ref"], pin, p["side"]), []).append(origin(frame)[:2])
    return sum(not any(near(m, (x - ox, y - oy)) for m in mine.get((ref, pin, side), ()))
               for ref, pin, x, y, side in truth["pads"])


def reference_board(item):
    pcb, edges = THIRD_PARTY / item[0], item[1]
    results = []
    with tempfile.TemporaryDirectory(prefix="wyred-3d.") as tmp:
        copy = Path(tmp) / pcb.name     # KiCad writes beside the board it opens
        copy.write_bytes(pcb.read_bytes())
        scene_path = gen.scene_from_pcb(pcb, Path(tmp) / "out")
        catalogue = gen.part_models()
        module = gen.generate(scene_path, Path(tmp) / "out", catalogue)
        model = BoardModel(scene=load_scene(scene_path), show_parts=False)
        truth = kicad_says(copy)
        name = pcb.stem
        results.append((module.is_file(), "%s: model generated" % name))
        n = len(truth["pads"])
        mine = sum(len(p["pads"]) for p in model.scene["components"])
        results.append((n == mine and n > 0, "%s: all %d pads present" % (name, n)))
        bad = wrong_pads(model, truth)
        results.append((bad == 0, "%s: every pad where KiCad puts it (%d wrong)" % (name, bad)))
        size = [max(c) for c in zip(*model.scene["outline"])]
        results.append((near(size, truth["size"], 0.2), "%s: board size %s" % (name, size)))
        found = set(model.edge_names())
        results.append((edges <= found, "%s: edge connectors %s" % (name, sorted(found))))
        bodies = md.shapes(md.choose(model.scene, catalogue))
        missed = pads_missed(model.scene, bodies)
        results.append((len(bodies) >= item[2] and not missed,
                        "%s: %d drawn parts, leads on their pads (missed: %s)"
                        % (name, len(bodies), missed[:12])))
        victim = next(p for p in model.scene["components"] if p["id"] in bodies
                      and type(bodies[p["id"]]).__name__ == "GullWing"
                      and len(bodies[p["id"]].left) != len(bodies[p["id"]].right))
        right = bodies[victim["id"]]
        turned = parts.GullWing(**{**{k: getattr(right, k) for k in (
            "body_x", "body_y", "height", "span_x", "lead")},
            "left": right.right, "right": right.left})
        results.append((bool(pads_missed(model.scene, {victim["id"]: turned})),
                        "%s: %s drawn backwards is caught" % (name, victim["id"])))
        glb = scene_path.with_suffix("").with_suffix(".glb")
        drilled = copper.drills(model.scene)
        wires = model.scene["copper"]
        results.append((len(wires["inner"]) == 2, "%s: two inner layers" % name))
        for side in ("top", "bottom", *wires["inner"]):
            if isinstance(side, dict):
                mine, side = copper.inner(model.scene, side) - drilled, side["z"]
            else:
                mine = copper.merge([copper.wiring(model.scene, wires[side]),
                                     copper.pads(model.scene, side)]) - drilled
            theirs = kicad_copper.faces(glb, model.scene, side) - drilled
            off = ((mine - theirs).area() + (theirs - mine).area()) / theirs.area()
            results.append((off < 0.02, "%s: %s copper is KiCad's (%.2f%% differs)"
                            % (name, side, 100 * off)))
        for side in ("top", "bottom"):
            coat = copper.coating(model.scene, side)
            theirs = kicad_copper.faces(glb, model.scene, side, ("soldermask",))
            off = ((coat - theirs).area() + (theirs - coat).area()) / theirs.area()
            bare = copper.pads(model.scene, side)
            shut = (bare ^ coat).area() / bare.area()
            results.append((off < 0.002 and shut < 0.2,
                            "%s: %s mask is KiCad's (%.2f%% differs), pads %.0f%% covered"
                            % (name, side, 100 * off, 100 * shut)))
        words = [copper.printing(model.scene, side).area() for side in ("top", "bottom")]
        results.append((words[0] > 5, "%s: lettering, %.0f and %.0f mm2" % (name, *words)))
        plain, finest = (BoardModel(scene=model.scene, bodies=bodies, detail=d)
                         for d in ("simple", "full"))
        same = all(np.allclose(finest.at("part", p["id"]).A, model.at("part", p["id"]).A)
                   for p in model.scene["components"])
        wide = [md.bounds(m) for m in (plain, finest)]
        skin = copper.THICKNESS + copper.COATING + copper.PRINT    # a bare face gains this
        fits = np.allclose(wide[0], wide[1], atol=skin + 0.001)
        results.append((same and fits, "%s: full detail has the same anchors and size %s"
                        % (name, "" if fits else wide)))
        problems: list = []
        real = meshes.load_meshes(glb, model.scene, problems)
        results.append((not problems, "%s: every KiCad part model is usable %s"
                        % (name, problems or "")))
        far = []
        for p in model.scene["components"]:
            if p["size_source"] == "3d model" and p["id"] in real:
                size = real[p["id"]].bounds()
                t, up = model.scene["thickness"], p["side"] == "top"
                theirs = (t - p["reach"], t + p["height"]) if up else (-p["height"], p["reach"])
                if not np.allclose((size[2], size[5]), theirs, atol=0.01):
                    far.append((p["id"], size, theirs))
        with_size = [p["id"] for p in model.scene["components"] if p["size_source"] == "3d model"]
        results.append((not far and set(with_size) <= set(real),
                        "%s: %d exact parts are where KiCad has them %s"
                        % (name, len(real), far[:3] or "")))
        exact = BoardModel(scene=model.scene, bodies=bodies, detail="exact", mesh_file=glb)
        whole, fine = md.bounds(exact), md.bounds(finest)
        results.append((np.allclose(whole, fine, atol=md.TOLERANCE),
                        "%s: exact detail has the same size %s"
                        % (name, "" if np.allclose(whole, fine, atol=md.TOLERANCE)
                           else (whole, fine))))
        page = module.with_name(glb.stem + ".full.html").read_text(encoding="utf-8")
        results.append(("@GLB@" not in page and len(page) > glb.stat().st_size,
                        "%s: full 3D page written" % name))
        moved = json.loads(json.dumps(model.scene))
        victim = next(p for p in moved["components"] if len(p["pads"]) > 1)
        for q in victim["pads"]:
            q["at"][0] += 0.05
        bad = wrong_pads(BoardModel(scene=moved, show_parts=False), truth)
        results.append((bad >= len(victim["pads"]) // 2 and bad > 0,
                        "%s: a part moved by 0.05 mm is caught" % name))
    return results


def main() -> int:
    small_board()
    part_shapes()
    absent = [str(p) for p in [KICAD_PYTHON] + [THIRD_PARTY / b[0] for b in BOARDS]
              if not p.is_file()]
    if absent:
        print("!!! SKIPPED: reference boards were NOT checked against KiCad; missing:")
        for p in absent:
            print("!!!   " + p)
    else:
        with ProcessPoolExecutor(3) as pool:
            for results in pool.map(reference_board, BOARDS):
                for result in results:
                    ok(*result)
    print("%s: %d failed" % ("FAIL" if FAILED else "PASS", len(FAILED)))
    return 1 if FAILED else 0


if __name__ == "__main__":
    raise SystemExit(main())
