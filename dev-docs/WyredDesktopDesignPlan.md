# Wyred Desktop — UI design and plan

*Status: DRAFT for Gianni, 2026-12-26. The board model (Phase 1) is built and
uncommitted; the desktop app is not started. Mockup:
[WyredDesktopMockup.html](./WyredDesktopMockup.html).*

## 0. What changed later on 2026-12-26

This plan was written before wyred was going to lay out boards itself. Now:

| Subject | Before | Now |
|---|---|---|
| Laying out | A person did it in KiCad | wyred's build does it. The app shows the result, and which rule caused each position |
| Board data | Read from a KiCad file | The same files the build writes: board, layout and parts |
| Checks | Each tool had its own output | One problem format for every tool (part identity proposal, §6) |
| Item names | Reference numbers | Lasting names, with numbers for people |
| 3D view | To be proven | The AnchorSCAD viewer already shows boards at four levels of detail, with each copper layer switchable |

**One app, five jobs.** Everything asked for so far fits one of these:

| Job | What you do there | First useful version needs |
|---|---|---|
| **See** | Look at the board in 3D or by layer. Hide, isolate, group by kind | Works today in the AnchorSCAD viewer, without grouping |
| **Ask** | Click a pad, part or track: what is it, why is it here, show me the source line | Clicking, and source lines recorded by the engine |
| **Choose** | Browse parts, see alternatives, stock, and what is unchecked | The parts database, which exists |
| **Judge** | Work through problems; compare two layouts side by side; later see heat or voltage as colours on the board | The shared problem format |
| **Build** | Run the build, watch the stages, approve or reject a rule that an AI model suggests | The build command |

Test fixtures and bench results become a sixth job later. They use the same board view.

**The app never holds design knowledge.** If it closed for ever, every board could still
be built from the command line. That keeps it from holding up the hardware.

**When to build it.** Design now, build after the first board is ordered. The first board
needs seeing, which works today. "Ask" is the first thing worth building, because it is
what makes a wrong layout quick to understand. Two things must be decided now, because
they reach into the engine: **lasting names** and **source lines**.

## 1. What it is for

See the real board in 3D, click anything on it, and learn what it is, why it is
there and whether it has been checked.

Requested on 2026-12-26: a desktop app built like Gyldan Admin, Gadren and the
AnchorSCAD viewer; the laid-out circuit board in 3D; and the board as an
**AnchorSCAD model with anchors for every piece on it**, so a case or test fixture
can attach to a connector or hole directly.

## 2. What someone would do

There are two ways in: start from an idea, or open a board that exists.

### Start from an idea

*Draft, from the voice discussion on 2026-12-26. To be confirmed.*

Worked example: a **keyboard switcher**. A small USB device plugs into each computer
and acts as its keyboard. Another takes the real keyboard and sends keystrokes over
Wi-Fi or Bluetooth. One switch flips between computers. Ideally both are the same
board in two modes.

| Step | The person | The app shows |
|---|---|---|
| 1. Describe | Says what they want, in their own words | The conversation with the agent |
| 2. Agree | Corrects and accepts a short brief | **Brief:** what it must do, and open questions, such as "how is the link paired and encrypted?" |
| 3. Choose | Accepts or changes the main parts | Candidates that fit or might fit, with reasons |
| 4. Review | Looks over the design | **Design:** supplies, functions and connections, each linked to the line of the brief it serves |
| 5. Lay out | Reviews what wyred laid out, and accepts or changes rules | The 3D board, the reason for each position, and any failed checks |
| 6. Enclose | Designs a case around it | Anchors for the USB plug, switch and mounting holes |
| 7. Order | Approves | What is still unchecked |

The agent proposes and the person accepts. Nothing the agent writes counts as agreed
or checked until a person says so.

This needs two tools that are not in §3 yet, **Conversation** and **Brief**, and a way
for the app to accept changes. wyred covers the electronics only: the firmware, which
is much of the work in this example, is outside it.

### Open an existing board

1. **Open a board.** It appears in 3D, fitted to the window, with the design on the
   left, details on the right and check results below.
2. **Ask "what is this?"** Click a chip. The same item lights up in the design list,
   and the Inspector shows its part, maker, kind, pins and check state.
3. **Ask "where is this?"** Click "Main supply 3.3 V" in the list. The part lights up
   on the board. **Isolate** hides everything else.
4. **Follow a connection.** Click the 3.3 V net to light up every part and pad on it.
5. **Ask "what else could I use?"** Alternatives lists parts of the same kind, split
   into *fits* and *might fit, because a limit is not recorded*.
6. **Work through problems.** Click a failed check to go to the parts involved.
7. **Build around the board.** Turn on Anchors, click one such as `at("edge", "J1")`, and
   copy its name into an AnchorSCAD case model.

Steps 1, 2, 3 and 7 of this second list make the first useful version. Starting from
an idea builds on the same screens, so it comes after them (Phase 5).

## 3. Screens

```text
┌ Wyred   RP2040 board              [ Find a part, net or requirement ] ┐
├ Design | Parts | Anchors ┬ 3D board ──────────────┬ Inspector ────────┤
│ Power                    │ Fit Top Bottom Anchors │ U1 Main supply    │
│  ▸ Main supply 3.3V  U1  │                        │ Part, maker, kind │
│ Functions                │     (the real board)   │ Limits, datasheet │
│ Connections              │                        │ Pins and nets     │
├ Checks | Differences from reference ───────────────┴──────────────────┤
│ Needs attention  U1  Maximum current is not recorded                  │
└───────────────────────────────────────────────────────────────────────┘
```

| Tool | Shows |
|---|---|
| Board | The laid-out circuit board. **3D:** orbit, pan, zoom, click, hide, isolate. **Flat:** each copper layer, with its tracks and pads, switched on or off |
| Design | What was asked for: supplies, functions, connections |
| Parts | The parts database, browsed through the concept graph |
| Anchors | Every named attachment point on the board |
| Inspector | Everything known about the selected item, and where each fact came from |
| Alternatives | Other parts that fit or might fit |
| Checks | Results that wyred's tools already produced |
| Differences | wyred's board against the reference board |

Each is a separate tab that can be moved, floated or closed. All follow one shared
selection.

**Rules for honesty**, carried over from [WyredUiDesign.md](./WyredUiDesign.md):

- The app shows what the tools produced. It never recalculates an answer.
- Missing information says "not recorded". It is never hidden or shown as passed.
- A component without a 3D model is drawn as a plain box and labelled as such.
- The first versions are read-only.

## 4. How it is built

```text
.kicad_pcb ─► wyred-3d ─► scene folder ─► wyred-desktop
                 │         board.glb          ▲
                 │         board.scene.json   │ wyred artifacts, parts database
                 └───────► AnchorSCAD model ──► cases, fixtures
```

### wyred-3d: the board as a model

New member, already named in WyredWorkflowDesign.md §3.5 (rung 2). It produces:

- **`board.glb`**: the detailed picture, exported by KiCad.
- **`board.scene.json`**: for each component, its reference, position, side, size,
  pads, nets and part id; also the board outline, holes and anchors.
- **An AnchorSCAD model**: the board and one simple box per component, with anchors.
  The real outline is extruded, so any board shape works.

The detailed picture and the AnchorSCAD model are kept apart. A case needs accurate
positions and clearances, not every solder joint, and detailed meshes would make
modelling slow.

| Anchor | Example | Comes from |
|---|---|---|
| Component | `at("part", "U1")` | Position and size on the board |
| Connector at the edge | `at("edge", "J1")` | The side of the part that passes the board edge |
| Hole | `at("hole", "H1")` | Board drill data |
| Any pad | `at("pad", "TP3", "1")` | Pad position |
| Board | corners, edges, top, bottom | Outline |

Parts can later carry their own AnchorSCAD models:
see [WyredPartsDatabaseDesign.md](./WyredPartsDatabaseDesign.md) §10.

Names come from reference numbers, so an anchor survives moving the part.

### wyred-desktop: the app

New member. A Python desktop app on `pyrolyze-gryth`, `pyrolyze-qt6` and GRIP:

- **Tools are Gryth plugins**, as in Gadren and Gyldan Admin. They share state only
  through GRIP values, chiefly the selected item.
- **Data code imports no window toolkit**, so it can be tested without a screen.
- **Slow work runs off the window's thread**, and late results are dropped.
- **The 3D view starts from the AnchorSCAD viewer.** Its scene is already a list of
  named parts with meshes, and its renderer already does picking and highlighting.
  Those modules are internal, so step 0.1 decides whether to import them, or ask
  for a public interface in the AnchorSCAD workspace.
- **Items are named** using the shape in WyredProposalEntityUri.md, which still
  awaits acceptance.

## 5. What was checked

| Question | Result |
|---|---|
| Can each component be clicked separately? | **Yes.** KiCad's GLB export names each component mesh by its reference |
| Is export fast enough? | 2.7 to 4.7 seconds per board, with tracks, on this Mac |
| How detailed is it? | 128,000 to 360,000 triangles; 7 to 16 MB |
| Are the 3D models there? | Bodies measured: RP2040 47 of 65 components (the rest are test points and holes), Watchy 65 of 86, MPPT 124 of 172. The first count of missing models was mostly old file names, now handled. Project-specific parts still need boxes |
| Does the AnchorSCAD viewer run on this Mac? | **Yes**, version 0.1.5, with the generated RP2040 model |
| Are the anchors right? | All 997 pads on the three boards match KiCad's own positions within 0.002 mm |

## 6. Two limits to know now

- **wyred's own layout is only a trial so far.** Until the build exists, the 3D view
  shows the three original boards and the trial board.
- **The Design list needs a wyred description of the board.** Watchy and MPPT have
  one. The RP2040 board gets one in Phase 2 of
  [WyredPlanThreeBoards.md](./WyredPlanThreeBoards.md). Until then the RP2040 shows
  3D, parts and anchors, but no Design list.

So RP2040 is the best first board for 3D, and Watchy for linking design to board.

## 7. Plan

**May change:** new members `wyred-3d` and `wyred-desktop`, and `dev-docs`.
**Reference only:** AnchorSCAD, Gyldan, Gryth, PyRolyze, GRIP, Gadren. Gaps found
there are written up for their own workspaces.

### Phase 0 — Prove the risky parts

*Milestone: the real RP2040 board on screen, with one click selecting one chip.*

| Step | Goal | Est. LOC |
|---|---|---|
| 0.1 | **Partly answered:** the AnchorSCAD viewer runs on this Mac and shows the generated RP2040 model. Left: draw the detailed GLB, select by click, and decide how to reuse the renderer | 200 |
| 0.2 | **Format in use** (`wyred.board-scene/2`). Left: write it down as a schema, with good and bad examples | 200 |

### Phase 1 — The board as a model (`wyred-3d`)

**Built 2026-12-26, uncommitted.** Generated for any board, never written by hand.
wyred's own board generation writes the geometry, and `run_gate.py` turns every
generated board into a model. Differences from the plan below: reading KiCad files is
in `wyred-kicad`, where that knowledge belongs; anchors are `at("part", "U1")`,
`at("pad", "U1", "3")`, `at("hole", "H1")` and `at("edge", "J1")`; and connector
openings are found from geometry, as the side of a part that passes the board edge,
so no facing direction has to be recorded. A connector set back from the edge gets no
such anchor. No GLB node is left unmatched silently: parts without a 3D model are listed.

*Milestone: a case model can attach to the USB connector of a real board.*

| Step | Goal | Est. LOC |
|---|---|---|
| 1.1 | Read a KiCad board into the scene format: outline, holes, components, pads, nets | 400 |
| 1.2 | Export the GLB, match every mesh to a component, and list those without a model | 300 |
| 1.3 | AnchorSCAD model with component, hole and board anchors | 400 |
| 1.4 | Connector openings, from a facing direction recorded per part | 200 |
| 1.5 | Check: each anchor matches its position in the KiCad file on all three boards; a moved part must fail | 250 |

### Phase 2 — See and click (`wyred-desktop`)

*Starts after the first board is ordered (§0). Covers "See" and "Ask".*

*Milestone: journeys 1, 2 and 7. Needs 0.2; can use hand-made scenes until Phase 1
is ready.*

| Step | Goal | Est. LOC |
|---|---|---|
| 2.1 | App window, opening a scene folder, saved layout | 300 |
| 2.2 | Board tool: draw, orbit, pan, zoom, fit, top and bottom | 450 |
| 2.3 | Shared selection: click, highlight, hide, isolate | 300 |
| 2.4 | Inspector, with part facts from the parts database | 350 |
| 2.5 | Anchors tool: list, show, copy the name | 250 |
| 2.6 | Flat view: copper layers, tracks and pads, using the same selection. Needs 2.3 | 400 |

### Phase 3 — Link the board to the design

*Milestone: journeys 3 and 4 on Watchy and MPPT. Steps are independent.*

| Step | Goal | Est. LOC |
|---|---|---|
| 3.1 | Design tool, from wyred's emitted files | 400 |
| 3.2 | Highlight a net across the board | 300 |
| 3.3 | Find box: part, net or requirement | 250 |

### Phase 4 — Decide and fix

*Milestone: journeys 5 and 6. Steps are independent.*

| Step | Goal | Est. LOC |
|---|---|---|
| 4.1 | Parts tool and Alternatives, through `wyred_parts.find` | 400 |
| 4.2 | Checks tool. Needs the gate to save its results to a file | 350 |
| 4.3 | Differences from the reference board | 350 |

### Phase 5 — Start from an idea

*Milestone: the keyboard switcher goes from a conversation to a reviewed wyred design.
Needs its own design first: how the agent connects, where the brief is stored, and
how a person accepts a change.*

**Later, not planned:** other editing, expert rules, several boards together, shared
sessions, bench measurements.

## 8. Decisions needed

1. **What happens to the web UI?** On 2026-07-13 the wyred UI was set to be a web app
   on `gryth-ui`, and its first phase is built in `wyred-ui`. Proposed: the desktop
   app becomes the main UI, and `wyred-ui` is paused, not deleted. Its rules and user
   journeys still apply.
2. **New repositories.** `wyred-3d` and `wyred-desktop` need creating. Proposed:
   start both as local folders and create the GitHub repositories when you say so.
3. **First board.** Proposed: RP2040 for Phases 0 to 2, then Watchy for Phase 3.
4. **Order of work.** Proposed: viewing a board first, then starting from an idea.
   The other way round gives the bigger result sooner, but has more unknowns.
